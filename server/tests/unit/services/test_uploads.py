from unittest.mock import Mock, call

import pytest
from botocore.exceptions import ClientError

from server.config import settings
from server.enums.attachments import AttachmentKind
from server.services.attachments import AttachmentService
from server.services.exceptions import InvalidInput
from server.services.storage import StorageService


@pytest.mark.parametrize(
    "raw,mime,kind",
    [
        ("  IMAGE/JPEG ", "image/jpeg", AttachmentKind.IMAGE),
        ("image/webp", "image/webp", AttachmentKind.IMAGE),
        ("video/quicktime", "video/quicktime", AttachmentKind.VIDEO),
        ("application/vnd.a+b", "application/vnd.a+b", AttachmentKind.FILE),
        (" ", "application/octet-stream", AttachmentKind.FILE),
    ],
)
def test_mime_and_kind(raw, mime, kind):
    assert AttachmentService.get_content_type(raw) == mime
    assert AttachmentService.get_kind(mime) is kind


@pytest.mark.parametrize(
    "mime", ["text", "a/", "text/plain; x", "a/b/c", "x/" + "a" * 254]
)
def test_invalid_mime(mime):
    with pytest.raises(InvalidInput, match="Malformed"):
        AttachmentService.get_content_type(mime)


@pytest.mark.parametrize(
    "mime,maximum",
    [
        ("image/png", settings.ATTACHMENT_MAX_IMAGE_SIZE),
        ("video/webm", settings.ATTACHMENT_MAX_VIDEO_SIZE),
        ("application/pdf", settings.ATTACHMENT_MAX_FILE_SIZE),
    ],
)
@pytest.mark.parametrize("size", [-1, 0, None])
async def test_invalid_declared_size(mime, maximum, size):
    session = Mock()
    with pytest.raises(InvalidInput, match=str(maximum)):
        await AttachmentService(session).create(
            chat_id=1,
            user_id=2,
            name="file",
            content_type=mime,
            size=maximum + 1 if size is None else size,
        )
    session.execute.assert_not_called()


def test_presigned_urls(signer):
    storage = StorageService()
    base = {"Bucket": settings.S3_BUCKET, "Key": "files/1"}
    assert storage.upload_url("files/1", "text/plain").endswith("put_object/files/1")
    signer.generate_presigned_url.assert_called_once_with(
        "put_object",
        Params=base | {"ContentType": "text/plain"},
        ExpiresIn=settings.S3_UPLOAD_URL_EXP_SECONDS,
    )
    url = storage.download_url("files/1", "А 1.txt", "text/plain")
    assert url.endswith("get_object/files/1")
    signer.generate_presigned_url.assert_called_with(
        "get_object",
        Params=base
        | {
            "ResponseContentType": "text/plain",
            "ResponseContentDisposition": "attachment; filename*=UTF-8''%D0%90%201.txt",
        },
        ExpiresIn=settings.S3_DOWNLOAD_URL_EXP_SECONDS,
    )


async def test_missing_object_and_best_effort_delete(s3):
    storage = StorageService()
    missing = ClientError({"Error": {"Code": "NoSuchKey"}}, "HeadObject")
    s3.head_object.side_effect = missing
    assert await storage.get_size("absent") is None
    s3.delete_object.side_effect = [missing, None]
    await storage.delete([])
    await storage.delete(["absent", "present"])
    assert s3.delete_object.await_args_list == [
        call(Bucket=settings.S3_BUCKET, Key=key) for key in ("absent", "present")
    ]
    s3.put_object.side_effect = ClientError({"Error": {"Code": "Denied"}}, "PutObject")
    with pytest.raises(ClientError, match="Denied"):
        await storage.upload("denied", b"x", "text/plain")


async def test_bucket_access_and_cors(s3):
    storage = StorageService()
    await storage.check_access()
    s3.head_bucket.assert_awaited_once_with(Bucket=settings.S3_BUCKET)
    origins = ["https://test.invalid"]
    s3.get_bucket_cors.return_value = {"CORSRules": [{"AllowedOrigins": origins}]}
    assert await storage.set_cors(origins) == origins
    (rule,) = s3.put_bucket_cors.await_args.kwargs["CORSConfiguration"]["CORSRules"]
    assert rule["AllowedOrigins"] == origins
    assert set(rule["AllowedMethods"]) == {"GET", "HEAD", "PUT"}
