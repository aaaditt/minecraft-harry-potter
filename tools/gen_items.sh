#!/bin/sh
# Draws the item models again with the generators of the modules, two at a time. Without names: core, creatures, mastery, story.
cd "$(dirname "$0")/.." || exit 1
run() { python "modules/$1/gen/$2.py" > "build/gen_$1.log" 2>&1 && tail -1 "build/gen_$1.log" | sed "s/^/$1: /" || { echo "$1 FAILED"; tail -5 "build/gen_$1.log"; }; }
one() { case $1 in bosses|creatures) run "$1" resources;; *) run "$1" art;; esac; }
mkdir -p build; [ $# -gt 0 ] || set -- mastery creatures story core
n=0; for m in "$@"; do one "$m" & n=$((n + 1)); [ $((n % 2)) = 0 ] && wait; done; wait
