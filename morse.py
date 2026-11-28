# -*- coding: utf-8 -*-
"""
Created on Sun May  3 22:19:25 2026

@author: pinto
"""

MORSE_TREE = {"letter": None,
              ".": {"letter": "E",
                    ".": {"letter": "I",
                          ".": {"letter": "S", ".": {"letter": "H"}, "-": {"letter": "V"}},
                          "-": {"letter": "U", ".": {"letter": "F"}}},
                    "-": {"letter": "A",
                          ".": {"letter": "R", ".": {"letter": "L"}},
                          "-": {"letter": "W", ".": {"letter": "P"}, "-": {"letter": "J"}}}},
              
              "-": {"letter": "T",
                    ".": {"letter": "N",
                          ".": {"letter": "D", ".": {"letter": "B"}, "-": {"letter": "X"}},
                          "-": {"letter": "K", ".": {"letter": "C"}, "-": {"letter": "Y"}}},
                    "-": {"letter": "M",
                          ".": {"letter": "G", ".": {"letter": "Z"}, "-": {"letter": "Q"}},
                          "-": {"letter": "O"}}}}

to_morse = {}
from_morse = {}


def build_dictionaries(node=MORSE_TREE, code=""):

    letter = node.get("letter")

    if letter is not None:
        to_morse[letter] = code
        from_morse[code] = letter

    for symbol in (".", "-"):
        if symbol in node:
            build_dictionaries(node[symbol], code + symbol)


build_dictionaries()

def get_path(code):

    node = MORSE_TREE
    path = []

    for symbol in code:
        node = node[symbol]
        path.append(node["letter"])

    return path
