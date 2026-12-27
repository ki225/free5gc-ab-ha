#!/usr/bin/env bash
set -euo pipefail

# Build only the sources included in this checkout.
project_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
names=(amf smf upf nrf)
if [[ $# == 1 && $1 == --all ]]; then
    names+=(ausf udm udr pcf nssf chf)
elif [[ $# != 0 ]]; then
    echo "Usage: $0 [--all]" >&2
    exit 2
fi

sources=()
for nf in "${names[@]}"; do
    sources+=("$project_dir/NFs/$nf")
done

for source in "${sources[@]}"; do
    if [[ ! -f "$source/go.mod" || ! -d "$source/cmd" ]]; then
        echo "Missing source checkout: $source" >&2
        exit 1
    fi
done

mkdir -p "$project_dir/bin"
for i in "${!names[@]}"; do
    echo "Building ${names[$i]} from ${sources[$i]}"
    (
        cd -- "${sources[$i]}"
        CGO_ENABLED=0 go build -mod=readonly -o "$project_dir/bin/${names[$i]}" ./cmd
    )
done
