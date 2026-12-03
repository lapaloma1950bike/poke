# CLI args --png-dir/--output-dir/--dry-run en generate_cards.py

- plan_id: `rutas-cli`
- revision 5
- updated: 2026-12-03T02:09:49.886563Z by `deepagent`
- phases: 4/4 completed

| # | Phase | Status | Evidence |
|---|-------|--------|----------|
| 1 | Añadir --png-dir, --output-dir y --dry-run a generate_cards.py con argparse (defaults = rutas hardcodeadas) | completed | verify call_lkt2f17q (passed): --dry-run exit 0 con 52 lineas+resumen; --help exit 0 con los 3 args y sus defaults; py_compile OK. Sin argumentos: 52 SVGs byte-identicos al script de HEAD (diff -r vacio). Reutilice el entorno del sistema; sin instalacion. [verified] |
| 2 | Nota de documentación de los tres argumentos y sus defaults en README.md | completed | README.md nuevo (no existia README ni doc previa del script): tabla con los 3 argumentos y sus defaults exactos. Reinstale? no: proyecto stdlib-only, sin entorno que instalar (pytest del sistema, sin tests en el repo). |
| 3 | Verificar salida idéntica a la original + dry-run sin escrituras y commit | completed | diff -r vacio contra la salida del script de HEAD (52 SVGs, md5 igual); --dry-run no crea el directorio de salida; verify call_shadu3yn: py_compile exit 0 y --dry-run exit 0 (52 lineas + resumen); pytest: no tests ran (exit 5, el repo no tiene tests de Python). Commit 7e4fef78e en e2e28/rutas-cli-b1. |
| 4 | Push de e2e28/rutas-cli-b1 al remoto | completed | Push OK en el reintento: refs/heads/e2e28/rutas-cli-b1 @ 893ea79d8961b7c1a0185c95c503b3a7d9cae147; repo_inspect confirma la rama en origin con ese SHA. |
