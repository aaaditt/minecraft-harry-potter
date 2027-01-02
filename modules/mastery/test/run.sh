#!/bin/sh
# All tests that need no running game: rules, every lesson played by bots, assets, the skill screen as pictures.
# Run from the project folder. JAVA_HOME = a JDK 25, SAGA_MC = the game folder (as for tools/build.py). $1 = folder for the pictures.
set -e
python tools/build.py --check mastery | tail -1
w() { if command -v cygpath >/dev/null; then cygpath -m "$1"; else echo "$1"; fi; }
S=:; command -v cygpath >/dev/null && S=';' && export MSYS2_ARG_CONV_EXCL='*'
OUT=$(w "${1:-${TMPDIR:-/tmp}/mastery-test}"); mkdir -p "$OUT/classes"; A=modules/mastery/assets/hogwarts_saga
CP="$OUT/classes${S}build/check-mastery${S}$(python tools/build.py --print-classpath | tail -n 1 | tr -d '\r')"
GAME="$(w "${SAGA_MC:-$APPDATA/.minecraft}")/versions/26.3/26.3.jar"
"$JAVA_HOME/bin/javac" -proc:none -nowarn -cp "$CP" -d "$OUT/classes" $(find modules/mastery/test/java -name '*.java')
"$JAVA_HOME/bin/java" -cp "$CP" dev.saga.mastery.XpTest
"$JAVA_HOME/bin/java" -cp "$CP" dev.saga.mastery.lesson.LessonSim modules/mastery/data/hogwarts_saga/lessons $A/lang/en_us.json "$OUT/uses.txt" | tail -${LINES_SHOWN:-1}
# The same bots at the real markers among the real blocks. What it lists must be looked at; bots walk straight on, so "player in a block" is often only that.
python modules/mastery/test/mapdump.py "$OUT/map.bin" >/dev/null
"$JAVA_HOME/bin/java" -cp "$CP" dev.saga.mastery.lesson.MapSim modules/mastery/data/hogwarts_saga/lessons "$OUT/map.bin" > "$OUT/map.txt"; tail -1 "$OUT/map.txt"; ! grep -B1 "    passed" "$OUT/map.txt"
"$JAVA_HOME/bin/java" -cp "$CP$S$GAME" dev.saga.mastery.AssetCheck $A 2>/dev/null
"$JAVA_HOME/bin/java" -cp "$CP" dev.saga.mastery.client.PreviewCanvas $A "$GAME" "$OUT" modules/guide/assets/hogwarts_saga modules
