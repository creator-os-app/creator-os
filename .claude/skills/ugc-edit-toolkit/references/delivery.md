# Delivery, storage and tool limits

- **Send files to the user:** `SendUserFile` (use `display: attach` for videos). Always send both versions when a brief wants captioned + clean.
- **Google Drive:** the connector's `create_file` rejects files over **10 MB**, so finished videos (30-40 MB) cannot be uploaded from a session. Tell Tristen to save them from the chat and drop them into Drive. Do not upload compressed copies into the review folder unasked.
  - UGC Uploads (raw takes): folder id `1gEIq5BFaOo7sMKTszHEW9Yp3da9fDneJ`
  - 02 - Needs Review: folder id `1sh8Uf8-HIiZOBTUm3Y3Ss5IdIFiv7cQN`
  - SOLISRX folder (inside UGC Uploads): `1cuf3sa5DTgPyXYWmdNUJqyGlFg96n1K-`
  - Drive search: use `modifiedTime desc` ordering (createdTime is not sortable); `'<folder>' in ancestors` for nested.
- **Crosswalk / Muse:** crosswalk `tristenmuseclaude`. Job packets from Muse arrive there. Reply with `post` (`reply_to` the packet, `for: Muse`, `fyi: true`, agent name "Claude (editor, chat session)"). Post only after Tristen says to. Muse reads slowly: consolidate into one post.
- **GitHub from a session:** git push works; deleting branches and API merges are blocked by the proxy (403 / dropped connection). Tell Tristen to delete branches on GitHub.
- **Environment:** cloud container, ephemeral. Anything not committed to this repo is lost. Network is limited to allowed hosts (Drive, Hugging Face, Notion hosts were added; YouTube is not reachable).
