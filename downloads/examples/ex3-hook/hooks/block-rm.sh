#!/usr/bin/env bash
# PreToolUse hook: block recursive, forced deletes (rm -rf etc.).
# A teaching example, not a security boundary (see README: Limits).
cmd=$(grep -oE '"command" *: *"(\\.|[^"\\])*"' | head -n 1 |
      sed -E 's/^"command" *: *"//; s/"$//; s/\\n/;/g; s/\\t/ /g')
while read -r -a w; do                  # one simple command per line
  [ "${w[0]}" = sudo ] && w=("${w[@]:1}")
  [ "${w[0]##*/}" = rm ] || continue
  flags=" ${w[*]:1} "
  if grep -qE -- ' -[[:alpha:]]*[rR]| --recursive' <<<"$flags" &&
     grep -qE -- ' -[[:alpha:]]*f| --force' <<<"$flags"; then
    echo "Blocked by hook: recursive forced delete." >&2
    exit 2                              # 2 = block; stderr goes to Claude
  fi
done < <(tr ';&|()' '\n' <<<"$cmd")
exit 0
