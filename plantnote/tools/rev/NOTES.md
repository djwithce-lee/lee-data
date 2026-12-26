# Daily run (since 12/24)
Work dir /home/claude/work (not in git): pub2/index.html, pub2/sprites/map.json, pub2/sprites/nN.webp.
If lost: re-download index.html + sprites/map.json from artifact 33371cca-4754-423c-a235-5986e0be1357 (read_file).
From plantnote/: python3 tools/rev/rev.py sheet ids a,b | sheet next 16 | promote '{..}' nN | cover "r:t,.." | remove "r:t,.." | dup term..
View /home/claude/work/cover.png. Test: node tools/rev/test.cjs <port> <search term> on http.server of pub2 (8765) and plantnote (8766).
Publish files: index.html, sprites/map.json, sprites/nN.webp (copy under /home/claude/pubout first), shared_live=public, artifact_title=식물노트.
Last sheet: n22 (12/26).
