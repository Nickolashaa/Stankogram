import pytest
from graphql import build_schema, get_named_type, is_leaf_type, is_required_argument

from server.graphql.schema import schema


def required_fields():
    contract = build_schema(schema.as_str())
    for operation, root in [
        ("query", contract.query_type),
        ("mutation", contract.mutation_type),
    ]:
        assert root is not None
        for name, field in root.fields.items():
            required = [
                arg for arg, spec in field.args.items() if is_required_argument(spec)
            ]
            if required:
                selection = (
                    "" if is_leaf_type(get_named_type(field.type)) else " {__typename}"
                )
                yield pytest.param(operation, name + selection, required, id=name)


@pytest.mark.parametrize("operation,field,required", list(required_fields()))
async def test_required_arguments_rejected_before_execution(
    api, operation, field, required
):
    response = await api.client.post(
        "/api", json={"query": f"{operation} {{ {field} }}"}
    )
    assert response.status_code == 200
    result = response.json()
    assert result.get("data") is None
    errors = result["errors"]
    for name in required:
        assert any(
            f"argument '{name}'" in e["message"] and "required" in e["message"]
            for e in errors
        ), errors


@pytest.mark.parametrize(
    "field,error",
    [
        (
            'createMessage(input:{chatId:1,text:"empty"}) {__typename}',
            "mentionedUserIds",
        ),
        ('userDelete(id:"not an int")', "Int cannot represent"),
        ("updateChat(chatId:1,input:{title:null}) {__typename}", "String!"),
    ],
)
async def test_invalid_inputs(api, field, error):
    await api.mutate(field, error=error)
