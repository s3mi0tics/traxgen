# Decisions

Locked decisions about how this project works: architectural choices, conventions, and resolved tradeoffs. A decision records what was decided and why, so a later session doesn't relitigate settled ground. Once something is locked, don't renegotiate it without raising a checkpoint.

One decision per file, written once and never changed afterwards. The one exception is what may never be kept, which comes out (*Never kept*, in `allostatik/workflow.md`). The file holds the decision's one table row and nothing else, no header row: three cells, the decision, the choice and the rationale. Write the first cell as a claim that says what the decision changes, not as a topic: it is the line the index carries, and the sentence the user approved at the close. The file's name starts with the session that wrote it, then a few words of the claim, as `s12-tests-run-before-every-commit.md`, so two sessions never pick the same name. Cite a decision by its file name.

A decision that changes later is still never edited. The change is a file in `../changes/` (`amended`, `superseded` or `retired`), and the index flags the decision's line with it. A correction is a new decision that names the one it corrects, and a `corrected` change file on the old one, naming the new one in `into`.

A decision converted from an old `decisions.md` is its row, byte for byte, and keeps its old number in three digits: `d034-…` is D034 (`CONVERTING.md` in the tool's repo).
