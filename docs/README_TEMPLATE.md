<!--
  README template for a script in Amazing-Python-Scripts.
  Copy this file to <Category>/<Your-Script-Name>/README.md and replace every part in <angle brackets>.

  The FIRST plain sentence after the title becomes the script's description
  in the `aps` menu, SCRIPTS.md and the category index. Make it one clear
  sentence that says what the script does, for example:
      "Merges several PDF files into one, in the order you choose."
  Avoid starting it with instructions ("Run…", "Install…"); those are skipped.
-->

# <Script Name>

<One sentence: what the script does and for whom.>

<Optional: a few bullets with the main features.>

## Requirements

- Python 3.8+
- Packages: listed in [`requirements.txt`](requirements.txt)
- <Anything else: an API key, Chrome, Tesseract, a webcam…>

## How to run

With the `aps` tool, from anywhere in the repository:

```bash
aps run <Category>/<Your-Script-Name> --venv      # installs requirements.txt in a private venv
aps run <Category>/<Your-Script-Name> -- <args>   # pass arguments after --
```

Or directly:

```bash
cd <Category>/<Your-Script-Name>
pip install -r requirements.txt
python <entry_file>.py <args>
```

## Usage

<Describe the inputs, command-line arguments and an example session.>

```text
$ python <entry_file>.py --example
<sample output>
```

## Configuration

<Environment variables or settings. Never commit real keys or passwords:
read them from environment variables or a `.env` file, and describe them here.>

## Output

<Screenshots, GIFs or sample output. Keep images small and inside this folder.>

## Author

<Your name> · [@<github-username>](https://github.com/<github-username>)

## Disclaimer

<Optional: for scrapers and bots, remind users to respect the website's terms of service and rate limits.>
