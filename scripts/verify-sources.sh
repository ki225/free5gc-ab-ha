#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."

if [[ -e .gitmodules || -n $(git ls-files -s | awk '$1 == "160000" {print $4}') ]]; then
    echo "Unexpected submodule in the project" >&2
    exit 1
fi

git diff --exit-code --quiet HEAD -- SOURCES.lock NFs webconsole || {
    echo "Tracked sources or SOURCES.lock have local changes" >&2
    exit 1
}

# Require every component exactly once, including webconsole files ignored by Git.
diff -u <(git ls-tree -d --name-only HEAD:NFs | sed 's|^|NFs/|'; echo webconsole) \
        <(cut -d ' ' -f1 SOURCES.lock | LC_ALL=C sort)
while read -r path commit tree url; do
    if [[ ! $commit =~ ^[0-9a-f]{40}$ || $url != https://github.com/* ||
          ! -f $path/go.mod || $(git rev-parse "HEAD:$path") != "$tree" ]]; then
        echo "Unexpected source tree or version for $path" >&2
        exit 1
    fi
    printf '%-16s %s\n' "$path" "$commit"
done < SOURCES.lock
