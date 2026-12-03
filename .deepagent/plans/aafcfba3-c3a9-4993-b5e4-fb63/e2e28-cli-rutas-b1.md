# CLI args for generate_cards.py (--png-dir/--output-dir/--dry-run)

- plan_id: `e2e28-cli-rutas-b1`
- revision 3
- updated: 2026-12-03T05:00:35.158603Z by `deepagent`
- phases: 5/5 completed

| # | Phase | Status | Evidence |
|---|-------|--------|----------|
| 1 | branch. Create branch e2e28/cli-rutas-b1 from default branch bbcbot-qt6 | completed | workspace_git branch base=bbcbot-qt6 -> e2e28/cli-rutas-b1 @3f5783a |
| 2 | impl. Add argparse (--png-dir, --output-dir, --dry-run) to generate_cards.py keeping current defaults | completed | argparse build_parser()+card_files()+main(argv); defaults unchanged; byte-identical SVGs vs HEAD script |
| 3 | tests. Add unittest test_generate_cards.py (defaults, alternative paths, dry-run writes nothing) | completed | python3 -m unittest test_generate_cards: 10 passed |
| 4 | docs. Document the new arguments in docs/gui_styling_howto.txt | completed | docs/gui_styling_howto.txt section 2.1: new args documented |
| 5 | verify. Run python -m unittest and manual checks, commit and push | completed | python3 -m unittest: 10 passed; commit ff725e7c9 pushed to refs/heads/e2e28/cli-rutas-b1 (remote sha matches) |
