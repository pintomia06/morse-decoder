# Morse Decoder

A visual Morse code encoder and decoder built with **Python** and **Tkinter**.

The application lets you encode text into Morse code or decode Morse code through timed mouse and keyboard inputs. A visual Morse tree highlights the path taken by each letter, making the encoding and decoding process easier to follow.

## Features

- **Text encoding:** Convert text into Morse code.
- **Interactive decoding:** Decode Morse code using mouse clicks or the Spacebar.
- **Morse tree visualization:** Follow each letter's path through a visual binary tree.
- **Animated encoding:** Watch the tree highlight each letter as it is encoded.
- **Two operating modes:** Switch between Encode and Decode.
- **Custom interface:** A PCB-inspired design with a dark blue background and green LED-style highlights.
- **Keyboard shortcuts:** Use Enter and Spacebar to interact with the application.

> Currently supports the letters A–Z. Numbers and punctuation are not supported.

## Preview

### Encode mode
![Encode mode](images/encoder.png)

### Decode mode
![Decode mode](images/decoder.png)

## Requirements

- Python 3.10 or newer
- Tkinter (included with most standard Python installations)

No external Python libraries are required.

## Installation

1. Clone this repository:

   ```bash
   git clone https://github.com/pintomia06/morse-decoder.git
   ```

2. Navigate to the project directory:

   ```bash
   cd morse-decoder
   ```

3. Run the application:

   ```bash
   python gui.py
   ```

## How to Use

### Encode mode

1. Select **Encode**.
2. Enter the text you want to convert.
3. Press **Run** or Enter.
4. Watch the Morse tree animate as each letter is encoded.
5. The resulting Morse code appears in the output box.

### Decode mode

1. Select **Decode**.
2. Hold the on-screen button or Spacebar to enter a Morse signal:
   - Short press = dot (`.`)
   - Long press = dash (`-`)
3. Wait briefly for the current letter to be decoded.
4. Press Enter to insert a space between words.

Use **Clear** to reset the current decoding session.

## Keyboard Controls

| Key | Action |
|---|---|
| Enter (Encode) | Run encoding |
| Spacebar (Decode) | Enter a Morse signal |
| Enter (Decode) | Finish the current letter and insert a word separator |

## How It Works

The application uses a **binary tree** to represent the Morse alphabet.

Each node represents a letter, and each branch represents a Morse symbol:

- Dot (`.`) follows one branch.
- Dash (`-`) follows the other branch.

The `morse.py` module stores the tree and recursively builds two dictionaries:

- `to_morse`: Maps letters to their Morse code.
- `from_morse`: Maps Morse code sequences back to letters.

The graphical interface in `gui.py` uses this structure to display and animate the path associated with each letter.

## Project Structure

```text
morse-decoder/
│
├── gui.py
├── morse.py
├── README.md
├── .gitignore
└── images/
    ├── encoder.png
    └── decoder.png
```

## Customization

Some interface and behavior settings can be adjusted directly in `gui.py`, including:

- Window dimensions
- Interface colors
- Fonts and text sizes
- Animation speed
- Dot and dash timing

## Future Improvements

- Support for numbers and punctuation.
- Sound effects for Morse signals.
- Adjustable animation speed through the interface.
- Additional visual themes.

## License

This project is intended for educational and personal portfolio purposes.
