# Untuk agent AI yang membuka repo ini

Repo ini berisi satu skill: membuat video chess edit 9:16 dari lagu dan partai catur, dengan papan 3D dan buah catur berkostum sebagai tokohnya. Tiap adegan lahir dari langkah partainya, jadi di sini sengaja tidak ada naskah atau video contoh untuk ditiru.

1. Baca `skills/chess-edit/SKILL.md`. Bagian atasnya sudah cukup untuk bekerja, sisanya dibuka kalau perlu.
2. Pindah ke folder `skills/chess-edit`. Semua perintah dijalankan dari sana.
3. Jangan menulis mesin render baru. Ulangi `python buat.py lanjut`: ia selalu mencetak satu langkah berikutnya.
4. Pengembang repo: sesudah mengubah mesin, jalankan `python uji/uji_catur.py`, `python uji/uji_ide.py`, dan `python uji/uji_pandu.py lagu.mp3`.

Kalau agentmu punya folder skill (Hermes, Claude Code, dan sejenisnya), salin folder `skills/chess-edit` utuh ke sana.
