# Shared paths for the drill scripts (source this from the repository root).
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
D=incoming-art/claude-drill-moves
W=$(cygpath -m "$PWD")
SP=$(cygpath -m "${SCRATCH:-$TEMP}")
