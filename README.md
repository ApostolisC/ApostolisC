<p><picture><source media="(max-width: 600px)" srcset="https://raw.githubusercontent.com/ApostolisC/ApostolisC/output/lock-narrow.svg"><img src="https://raw.githubusercontent.com/ApostolisC/ApostolisC/output/lock.svg" width="100%" alt="Apostolos Chasiotis. I build encrypted software that you can host yourself. A combination lock drawn from the last year of GitHub contributions."></picture></p>

I write security software, from the cryptography and the server to the web app and the signed releases. Most of my work goes into DockVault.

<p><picture><source media="(max-width: 600px)" srcset="https://raw.githubusercontent.com/ApostolisC/ApostolisC/output/stack-narrow.svg"><img src="https://raw.githubusercontent.com/ApostolisC/ApostolisC/output/stack.svg" width="100%" alt="What I work with. Languages: Python, JavaScript, TypeScript, SQL, also Java, Dart, Bash. Backend and data: FastAPI, Pydantic, SQLAlchemy, PostgreSQL, Redis, also Paramiko, Flask, Celery, MySQL, Prisma, Weaviate. Web, desktop and mobile: Plain JavaScript, React, Next.js, Electron, browser extensions, also Tailwind CSS, TanStack, WebRTC, Qt, Angular, Flutter. Cryptography and sign-in: AES-256-GCM, ECDH P-384, HKDF, Argon2id, passkeys, also Web Crypto, OpenID Connect, X25519 with ML-KEM-768 for connections. Machine learning: PyTorch, Transformers, scikit-learn, sentence-transformers, also the Claude and OpenAI APIs. Testing and delivery: Docker, GitHub Actions, pytest, Playwright, CodeQL, Grype, also SBOMs, signed releases, Azure with Bicep, Cloudflare Workers."></picture></p>

**[DockVault](https://github.com/DockVault/vault)** is an encrypted file vault that runs on your own server as a single Docker container. In a zero-knowledge vault the files are encrypted in the browser, so the server stores data it cannot read. Parts I have written: encryption with a key for every file, sign-in with passkeys and OpenID Connect, the SFTP server, group calls over WebRTC, and more than 1,500 test files.

**[DockVault Verify](https://github.com/DockVault/verify)** is a browser extension. It checks that the web code a vault sends you is exactly the code of a signed release.

Both are open source under AGPL-3.0.

<p><a href="https://github.com/DockVault/vault/releases/latest"><picture><source media="(max-width: 600px)" srcset="https://raw.githubusercontent.com/ApostolisC/ApostolisC/output/cipher-narrow.svg"><img src="https://raw.githubusercontent.com/ApostolisC/ApostolisC/output/cipher.svg" width="100%" alt="What is new in the latest DockVault release. A line sweeps across the notes and turns them into ciphertext and back."></picture></a></p>

[Website](https://dockvault.io) | [Documentation](https://vault.dockvault.io) | [All releases](https://github.com/DockVault/vault/releases) | [Contact](https://dockvault.io/contact)

<p><picture><source media="(max-width: 600px)" srcset="https://raw.githubusercontent.com/ApostolisC/ApostolisC/output/gauges-narrow.svg"><img src="https://raw.githubusercontent.com/ApostolisC/ApostolisC/output/gauges.svg" width="100%" alt="Contributions by year, contributions by day of the week, and public code by language."></picture></p>

**Why are there penguins?** In case you need a break from all the encryption. They aim with the same kind of random numbers that keys are made of, and still miss about half the time.

<p><picture><source media="(max-width: 600px)" srcset="https://raw.githubusercontent.com/ApostolisC/ApostolisC/output/penguins-narrow.svg"><img src="https://raw.githubusercontent.com/ApostolisC/ApostolisC/output/penguins.svg" width="100%" alt="A snowball fight between two penguins. Each has three lives, and one of them wins."></picture></p>

<details>
<summary>How this page is made</summary>

A [small Python script](https://github.com/ApostolisC/ApostolisC/tree/main/art) reads public GitHub data and draws the pictures. A GitHub Action runs it every six hours. There are no trackers, no fonts to load and no outside widgets, and even the letters are drawn by the script.

**The lock.** Each mark on the dial is one day of the last year, and a longer mark means more contributions (on a square root scale). The brass dots are DockVault releases. The dial turns to three numbers: my longest run of days, my busiest day, and the number of releases. Each one lines up a wheel, and when all three are in line the lock opens on the total. The total is GitHub's own count for the last year. It includes work in private repositories, but only as a number.

**The release notes.** The scrambled text is the same text, encrypted with a key stream made from the release number, and cut off where the line ends. It is only a drawing, not how DockVault encrypts files. The code is in [`cipher.py`](https://github.com/ApostolisC/ApostolisC/blob/main/art/cipher.py).

**The penguins.** [`fight.py`](https://github.com/ApostolisC/ApostolisC/blob/main/art/fight.py) plays three matches before anything is drawn. Each penguin decides for itself when to walk, throw, jump, duck, slide or step aside. How well it aims, whether it sees a ball coming and how fast it reacts are random too, and a hit counts only if the ball touches the body. The picture is a recording, so everyone sees the same matches until the next redraw. From 1 December to 6 January the penguins dress up for Christmas.

</details>
