#!/bin/sh
# Tests that need no running game: bots play the story. Run from the project folder. JAVA_HOME = a JDK 25. $1 = runs, $2 = anything for details
set -e
python modules/story/gen/people.py; python modules/story/gen/text.py
python tools/build.py --check story > "${TMPDIR:-/tmp}/story-build.txt" 2>&1 || { tail -20 "${TMPDIR:-/tmp}/story-build.txt"; exit 1; }
w() { if command -v cygpath >/dev/null; then cygpath -m "$1"; else echo "$1"; fi; }
S=:; command -v cygpath >/dev/null && S=';' && export MSYS2_ARG_CONV_EXCL='*'
OUT=$(w "${TMPDIR:-/tmp}/story-test"); mkdir -p "$OUT/classes"
CP="$OUT/classes${S}build/check-story${S}$(python tools/build.py --print-classpath | tail -n 1 | tr -d '\r')"
"$JAVA_HOME/bin/javac" -proc:none -nowarn -cp "$CP" -d "$OUT/classes" $(find modules/story/test/java -name '*.java')
"$JAVA_HOME/bin/java" -cp "$CP" dev.saga.story.script.EngineCheck
GAME="$(w "${SAGA_MC:-$APPDATA/.minecraft}")/versions/26.3/26.3.jar"
"$JAVA_HOME/bin/java" -cp "$CP$S$GAME" dev.saga.story.server.PropCheck 2>/dev/null
# the real blocks, so that nobody stands in a wall
if ! python modules/mastery/test/mapdump.py "$OUT/map.bin" >/dev/null 2>"$OUT/map.txt"; then
  tail -n 1 "$OUT/map.txt"; if [ -f "$OUT/map.bin" ]; then echo "NOTE the map cannot be read now: places are compared with an older copy of it"; else echo "NOTE the map cannot be read now: places are not compared"; fi
fi
"$JAVA_HOME/bin/java" -Dsaga.map="$OUT/map.bin" -Dsaga.models="$OUT/models.txt" -cp "$CP" dev.saga.story.script.StoryBots . "${1:-5}" $2
# the figures built and posed by the game's model classes; gen/show.py makes pictures of faces.bin. bosses and creatures lend a few bodies
"$JAVA_HOME/bin/java" -cp "$CP${S}modules/story${S}modules/bosses${S}modules/creatures" dev.saga.story.client.FigureCheck modules/story/assets/hogwarts_saga "$OUT/faces.bin"
# item definitions, models and sounds read by the game's own readers, and a model for every prop the bots met
GAME="$(w "${SAGA_MC:-$APPDATA/.minecraft}")/versions/26.3/26.3.jar"
"$JAVA_HOME/bin/java" -cp "$CP$S$GAME" dev.saga.story.client.AssetCheck modules/story/assets/hogwarts_saga "$(cat "$OUT/models.txt")" 2>/dev/null
