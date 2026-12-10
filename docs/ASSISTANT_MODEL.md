# Health Assistant model: setup

There are two ways to give the assistant a model. Use Ollama if you already have it. Use a model file if you do not.

## Option A: Ollama (you already downloaded a model)

MEDILENS talks to Ollama on your own laptop. Nothing goes to the internet. No file needs to be copied.

1. Make sure Ollama is running (its icon is in the Windows tray) and the model is installed. In PowerShell:
   ```
   ollama list
   ```
   You should see your Qwen model, for example `qwen3.5:4b`.
2. Update the project files and rebuild once:
   ```
   docker compose up -d --build
   ```
3. Sign in as admin and open **Admin Panel, System**. The Language model card should say "Ollama model ... is connected". The Health Assistant page shows the same under its title.
4. Ask a question. The grey chip under the answer shows "Ollama qwen3.5:4b" when the model wrote it. The first answer is slow while Ollama loads the model.

MEDILENS picks the first model with `qwen` in its name. To force a model, open `docker-compose.yml` and put the exact name from `ollama list` in `MEDILENS_OLLAMA_MODEL`, then run `docker compose up -d`.

If System says Ollama is not reachable:
1. Open this address in your browser: http://localhost:11434 . It should say "Ollama is running".
2. Quit Ollama from the tray icon. In Windows, search "Edit environment variables for your account", add a new variable `OLLAMA_HOST` with the value `0.0.0.0`, click OK, and start Ollama again.
3. If Windows asks about the firewall, allow Ollama on private networks.
4. Run `docker compose restart backend` and check System again.

To turn Ollama off and use only a model file, set `MEDILENS_OLLAMA` to `off` in `docker-compose.yml`.

## Option B: a model file (GGUF)

The assistant works without a model. It then shows the best matching passages from the knowledge base, in English, Urdu or Roman Urdu. A model is optional. It rewrites those passages as a short, friendly answer. The answer is thrown away if it adds a medicine amount that is not in the sources or tells the user to stop a medicine.

## 1. Pick a model

Use a small model in GGUF format. These two work well on a normal laptop:

| Laptop | Model file to download | Size |
| --- | --- | --- |
| 8 GB RAM or more (recommended) | `qwen2.5-3b-instruct-q4_k_m.gguf` | about 2 GB |
| 4 to 6 GB RAM | `qwen2.5-1.5b-instruct-q4_k_m.gguf` | about 1 GB |

Download page (free, needs a normal browser):
- 3B: https://huggingface.co/Qwen/Qwen2.5-3B-Instruct-GGUF
- 1.5B: https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF

On the page, open the **Files and versions** tab and click the download arrow next to the `q4_k_m` file. Pick one file only. The `q4_k_m` file is the one you need.

I could not test the download links from my side. If a page has moved, search Hugging Face for "Qwen2.5 3B Instruct GGUF". Urdu answers from small models are simple. Always keep the sources visible.

## 2. Put the file in the project

Copy the `.gguf` file into this folder of the project:

```
medilens_v2\backend\models\
```

If the `models` folder does not exist, create it inside `backend`. The final path looks like this:

```
medilens_v2\backend\models\qwen2.5-3b-instruct-q4_k_m.gguf
```

Any file ending in `.gguf` is used. If there are several, the one with `qwen` in its name is used first. Do not rename the file to anything else.

## 3. Restart the backend

Open PowerShell in the project folder and run:

```
docker compose restart backend
```

## 4. Check that it works

1. Sign in as admin and open **Admin Panel, System**. The Language model card should say the file was found. It loads when the first question is asked.
2. Open **Health Assistant**, ask a question, and look at the grey chip under the answer. It shows the model file name when the model wrote the answer. It shows "passages only" when no model was used.

If System shows "llama-cpp-python is not installed", the model engine could not be installed when the image was built. Run `docker compose build --no-cache backend` and then `docker compose up -d`. This needs internet once.

## 5. Give Docker enough memory

Docker Desktop, Settings, Resources: set memory to at least 6 GB for the 3B model, 4 GB for the 1.5B model. Click Apply. The first answer is slow because the model loads. Later answers take a few seconds on a normal laptop.

## Notes for the report

- The model runs fully on this laptop. No question leaves the computer.
- The model only rewrites text that the knowledge base already contains. It does not decide medical facts.
- Time a few answers on your own laptop and write the numbers in the report.
