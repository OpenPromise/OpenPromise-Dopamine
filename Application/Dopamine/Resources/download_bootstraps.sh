#!/bin/sh
set -eu

fetch() {
    version="$1"
    expected="$2"
    file="bootstrap_${version}.tar.zst"
    url="https://apt.procurs.us/bootstraps/${version}/bootstrap-iphoneos-arm64.tar.zst"
    if [ ! -f "$file" ] || ! printf '%s  %s\n' "$expected" "$file" | shasum -a 256 -c - >/dev/null 2>&1; then
        curl --fail --location --retry 3 "$url" --output "$file"
    fi
    printf '%s  %s\n' "$expected" "$file" | shasum -a 256 -c -
}

fetch 1800 a99b39bb0344ee3b42bb961325038dceae7daaec500976f3b822cf36cccf020a
fetch 1900 8354c3aa1ecdad8ebc47d9a76dfca6f830a2b757278068bd33b98bf1d638a9cb
