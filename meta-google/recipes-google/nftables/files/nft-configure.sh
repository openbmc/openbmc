#!/bin/bash
set -o pipefail
shopt -s nullglob
declare -A basemap=()
i=0
for dir in /run/nftables /etc/nftables /usr/share/nftables; do
  for file in "$dir"/*.rules; do
    basemap["${file##*/}$i"]="$file"
  done
  (( i+=1 ))
done

files=()
if (( ${#basemap[@]} > 0 )); then
  while IFS= read -r key; do
    [[ -n $key ]] || continue
    echo "Loading ${basemap[$key]}" >&2
    files+=("${basemap[$key]}")
  done < <(printf '%s\n' "${!basemap[@]}" | sort -r)
fi

# Build the whole ruleset before running nft. nft commits whatever it reads as
# one transaction, so a truncated stream would replace the live ruleset with a
# partial one; bailing out before nft runs keeps the old ruleset intact.
ruleset=$'flush ruleset\n'
for file in "${files[@]}"; do
  if ! { exec {fd}<"$file"; } 2>/dev/null; then
    # Rules files are only removed through gbmc-net-lib, which queues another
    # nftables reload after the removal. Losing that race is expected, so skip
    # the file: this load then matches what the follow-up reload applies.
    if [[ ! -e $file ]]; then
      echo "Skipping $file: removed while loading (expected, follow-up reload pending)" >&2
      continue
    fi
    echo "Failed to open $file, keeping the current ruleset" >&2
    exit 1
  fi
  content=
  IFS= read -r -d '' -u "$fd" content || true
  exec {fd}<&-
  ruleset+=$'\n'"$content"$'\n'
done
printf '%s' "$ruleset" | nft -f - || exit
