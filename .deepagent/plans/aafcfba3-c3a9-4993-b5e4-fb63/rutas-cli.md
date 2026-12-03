# CLI args --png-dir/--output-dir/--dry-run en generate_cards.py

- plan_id: `rutas-cli`
- revision 3
- updated: 2026-12-03T01:34:08.479834Z by `deepagent`
- phases: 3/4 completed

| # | Phase | Status | Evidence |
|---|-------|--------|----------|
| 1 | Añadir --png-dir, --output-dir y --dry-run a generate_cards.py con argparse (defaults = rutas hardcodeadas) | completed | verify call_lkt2f17q (passed): --dry-run exit 0 con 52 lineas+resumen; --help exit 0 con los 3 args y sus defaults; py_compile OK. Sin argumentos: 52 SVGs byte-identicos al script de HEAD (diff -r vacio). Reutilice el entorno del sistema; sin instalacion. [verified] |
| 2 | Nota de documentación de los tres argumentos y sus defaults en README.md | completed | README.md nuevo (no existia README ni doc previa del script): tabla con los 3 argumentos y sus defaults exactos. |
| 3 | Verificar salida idéntica a la original + dry-run sin escrituras y commit | completed | diff -r vacio contra la salida del script de HEAD (52 SVGs, md5 igual); --dry-run no crea el directorio de salida; commit 7e4fef78e en e2e28/rutas-cli-b1. |
| 4 | Push de e2e28/rutas-cli-b1 al remoto | cancelled | BLOCKED: workspace_git push de refs/heads/e2e28/rutas-cli-b1 falla siempre con {"code":"repo_push_failed","reason":"download_refused:file_not_found","blocked":true} (probado ref solo, ref+remote, ref+repo_url, ref+remote+repo_url, ref+branch+remote, cwd+ref). El commit 7e4fef78e queda solo en local. |
