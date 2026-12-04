BRANCH=$(git branch --show-current)

git add ./docs/ && \
git commit -m "docs:update note" && \
git push origin "$BRANCH"
