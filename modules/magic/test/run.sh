#!/bin/sh
# All tests that need no running game: Quidditch by bots, every screen as a picture, survival sources, and the mixins in Fabric's class loader.
# Run from the project folder. JAVA_HOME = a JDK 25, SAGA_MC = the game folder (as for tools/build.py). $1 = folder for the pictures. Takes about three minutes.
set -e
python tools/build.py --check magic | tail -1
w() { if command -v cygpath >/dev/null; then cygpath -m "$1"; else echo "$1"; fi; }
S=:; command -v cygpath >/dev/null && S=';' && export MSYS2_ARG_CONV_EXCL='*'
OUT=$(w "${1:-${TMPDIR:-/tmp}/magic-test}"); mkdir -p "$OUT/classes"
CP="$OUT/classes${S}build/check-magic${S}$(python tools/build.py --print-classpath | tail -n 1 | tr -d '\r')"
"$JAVA_HOME/bin/javac" -proc:none -nowarn -cp "$CP" -d "$OUT/classes" $(find modules/magic/test/java -name '*.java')
"$JAVA_HOME/bin/java" -cp "$CP" GameSim
python modules/magic/test/icons.py "$OUT/icons"
FH=$(echo "$CP" | tr ';' '\n' | grep four_houses- | head -n 1); [ "$S" = : ] && FH=$(echo "$CP" | tr : '\n' | grep four_houses- | head -n 1)
"$JAVA_HOME/bin/java" -cp "$CP" dev.saga.magic.client.PreviewCanvas . "$(w "${SAGA_MC:-$APPDATA/.minecraft}")/versions/26.3/26.3.jar" "$OUT/pictures" "$FH"
"$JAVA_HOME/bin/java" -cp "$CP" dev.saga.magic.client.MeshView modules/magic/assets/hogwarts_saga "$OUT/faces.txt"
python modules/magic/gen/docs.py
python modules/magic/test/load.py --work "$OUT/load" | sed 's/.*\]: //' | grep -E 'FAIL|ALL PASS|Exception|Caused'
