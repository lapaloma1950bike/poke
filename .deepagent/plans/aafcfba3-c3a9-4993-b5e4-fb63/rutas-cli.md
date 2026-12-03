# CLI args --png-dir/--output-dir/--dry-run en generate_cards.py

- plan_id: `rutas-cli`
- revision 2
- updated: 2026-12-03T01:32:21.519907Z by `deepagent`
- phases: 2/3 completed

| # | Phase | Status | Evidence |
|---|-------|--------|----------|
| 1 | Añadir --png-dir, --output-dir y --dry-run a generate_cards.py con argparse (defaults = rutas hardcodeadas) | completed | verify call_lkt2f17q (passed): --dry-run exit 0 con 52 lineas+resumen; --help exit 0 con los 3 args y sus defaults; py_compile OK. Sin argumentos: 52 SVGs byte-identicos al script de HEAD (diff -r vacio). Reutilice el entorno del sistema; sin instalacion. [verified] |
| 2 | Nota de documentación de los tres argumentos y sus defaults en README.md | completed | README.md nuevo (no existia README ni doc previa del script): tabla con los 3 argumentos y sus defaults exactos. |
| 3 | Verificar salida idéntica a la original + dry-run sin escrituras, commit y push de e2e28/rutas-cli-b1 | in_progress | — |
