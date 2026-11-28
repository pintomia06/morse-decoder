# -*- coding: utf-8 -*-
"""
Created on Mon Jul  6 00:10:08 2026

@author: pinto
"""

import tkinter as tk
from morse import to_morse, from_morse, get_path
import time

BG = "#0A1625"          # Dark blue board
WIRE = "#AFC4D6"        # PCB traces
NODE = "#5A6A55"        # Inactive component
ACTIVE = "#37FF5B"      # Green LED
CENTER = "#FF5533"      # Red center block
TEXT = "#E8EEF5"

# These colors use hexadecimal format (#RRGGBB).
# You can use https://htmlcolorcodes.com/ to choose new ones.

class MorseGUI:

    # Building the interface
    def __init__(self, root):     

        self.root = root
        self.root.title("Morse Decoder")
        self.root.geometry("300x530") # Change this if you want a larger or smaller window.
        self.root.resizable(False, False)
        self.root.configure(bg=BG)

        self.nodes = {}
        self.lines = {}
        self.animating = False

        self.mode = tk.StringVar(value="encode")
        
        self.current_morse = ""
        self.press_time = 0
        self.pause_job = None
        self.key_down = False

        self.make_widgets()
        self.draw_tree()
        self.update_mode()
        
        self.root.bind("<Return>", self.start_animation)
        self.root.bind("<Return>", self.decode_space)
        
    def make_widgets(self):
        
        mode_frame = tk.Frame(self.root, bg=BG)
        mode_frame.pack(pady=(8, 4))
        
        # Mode selection (Encode/Decode)
        tk.Radiobutton(mode_frame, text="Encode",variable=self.mode, 
                       value="encode", command=self.update_mode, 
                       bg=BG, fg=TEXT, selectcolor=BG, 
                       activebackground=BG, activeforeground=ACTIVE,
                       font=("Arial", 10, "bold")).pack(side="left", padx=12)
        
        tk.Radiobutton(mode_frame, text="Decode",variable=self.mode, 
                       value="decode", command=self.update_mode, 
                       bg=BG, fg=TEXT, selectcolor=BG, 
                       activebackground=BG, activeforeground=ACTIVE,
                       font=("Arial", 10, "bold")).pack(side="left", padx=12)
        
        self.input_section = tk.Frame(self.root, bg=BG)  # Input text box
        self.input_section.pack(padx=15, pady=5)
        
        self.tree_section = tk.Frame(self.root, bg=BG)  # Morse tree canvas
        self.tree_section.pack()
        
        self.output_section = tk.Frame(self.root, bg=BG)  # Output box
        self.output_section.pack(padx=15, pady=12)
        
        self.controls_section = tk.Frame(self.root, bg=BG)
        self.controls_section.pack(pady=5)

        self.input_frame = tk.Frame(self.input_section, bg=BG)
        self.input_frame.pack()
        
        self.input_box = tk.Text(self.input_frame, height=2, width=28,
                                 font=("Consolas", 12), wrap="word",
                                 bg="#D7E8C5", fg="black")

        self.input_box.pack(side="left")
        self.input_box.bind("<Return>", self.run_from_text)
    
        input_arrows = tk.Frame(self.input_frame, bg=BG)
        input_arrows.pack(side="left", padx=(3, 0))
    
        up = tk.Label(input_arrows, text="▲", bg=BG,
                      fg="gray80", cursor="hand2", 
                      font=("Arial", 7))
        up.pack()
    
        down = tk.Label(input_arrows, text="▼", bg=BG,
                      fg="gray80", cursor="hand2", 
                      font=("Arial", 7))
        down.pack()
        up.bind("<Button-1>", lambda e: self.input_box.yview_scroll(-1, "units"))

        down.bind("<Button-1>", lambda e: self.input_box.yview_scroll(1, "units"))
    
        self.canvas = tk.Canvas(self.root, width=260,
                                height=310, bg=BG,
                                highlightthickness=0)
    
        self.canvas.pack(in_=self.tree_section)

        self.output_frame = tk.Frame(self.output_section, bg=BG)
        self.output_frame.pack()
        
        self.output_box = tk.Text(self.output_frame, height=2, width=28,
                                  font=("Consolas", 12), wrap="word",
                                  bg="#D7E8C5", fg="black",
                                  state="disabled")
        
        self.output_box.pack(side="left")

        output_arrows = tk.Frame(self.output_frame, bg=BG)
        output_arrows.pack(side="left", padx=(3, 0))
        
        out_up = tk.Label(output_arrows, text="▲", bg=BG,
                          fg="gray80", cursor="hand2",
                          font=("Arial", 7))
        out_up.pack()
        
        out_down = tk.Label(output_arrows, text="▼", bg=BG,
                            fg="gray80", cursor="hand2",
                            font=("Arial", 7))
        out_down.pack()
        
        out_up.bind("<Button-1>", lambda e: self.output_box.yview_scroll(-1, "units"))
        
        out_down.bind("<Button-1>", lambda e: self.output_box.yview_scroll(1, "units"))
        
        self.buttons = tk.Frame(self.controls_section, bg=BG)
        self.buttons.pack(pady=5)
        
        tk.Button(self.buttons, text="Run", width=10,
                  command=self.start_animation).pack(side="left", padx=4)

        tk.Button(self.buttons, text="Clear", width=10,
                  command=self.clear).pack(side="left", padx=4)
        
        self.tap_button = tk.Button(self.controls_section, text=" ● ",
                                    font=("Arial", 17),
                                    bg="#C83A3A", fg="white",
                                    width=20, height=1)
        
        self.decode_clear = tk.Button(self.controls_section,
                                      text="Clear", width=10,
                                      command=self.clear_decode)
        
        self.decode_hint = tk.Label(self.controls_section,
                                    text="SPACE / Button = Tap                         ENTER = New Word",
                                    bg=BG, fg="gray40", font=("Arial", 8))

        self.tap_button.bind("<ButtonPress-1>", self.start_press)
        self.tap_button.bind("<ButtonRelease-1>", self.end_press)
        self.root.bind("<KeyPress-space>", self.space_press)
        self.root.bind("<KeyRelease-space>", self.space_release)
        # Keyboard shortcuts:
            # Enter = Run (Encode mode)
            # Space = Tap Morse (Decode mode)
            # Enter (Decode mode) = New word
    
    # Drawing the Morse tree
    def draw_label(self, letter, x, y):
        offsets = {"G": (12, -12), "Z": (12, -12),
                   "N": (12, -12), "D": (12, -12),
                   "B": (12, -12), "V": (14, -12),
                   "C": (12, -12),

                   "A": (-15, -12), "W": (-15, -12), 
                   "J": (-15, -12), "U": (-15, -12),
                   "F": (-15, -12),}

        dx, dy = offsets.get(letter, (0, -13))
        
        self.canvas.create_text(x + dx, y + dy, text=letter,
                                fill=TEXT, font=("Arial", 8, "bold"))
        
    def draw_dot(self, letter, x, y):

        r = 6
        item = self.canvas.create_oval(x-r, y-r, x+r, y+r,
                                       fill="#4B5D47",
                                       outline="#C0D6E8", width=2)
    
        self.nodes[letter] = item
        self.draw_label(letter, x, y)
        
    def draw_dash(self, letter, x, y):
    
        item = self.canvas.create_rectangle(x-8, y-4, x+8, y+4,
                                            fill="#4B5D47",
                                            outline="#C0D6E8",
                                            width=2)
    
        self.nodes[letter] = item
        self.draw_label(letter, x, y)
        
    def draw_wire(self, x1, y1, x2, y2, parent, child):

        wire = self.canvas.create_line(x1, y1, x2, y2, 
                                       fill=WIRE, width=2,
                                       capstyle=tk.ROUND)

        self.lines[(parent, child)] = wire
        
    def draw_tree(self):

        # Each wire represents a possible move through
        # the Morse tree.
        self.draw_wire(90, 25, 55, 25, "T", "M")
        self.draw_wire(55, 25, 20, 25, "M", "O")
        self.draw_wire(90, 25, 145, 25, "T", "E")
        
        self.draw_wire(90, 25, 90, 165, "T", "N")
        self.draw_wire(90, 165, 90, 250, "N", "D")
        self.draw_wire(90, 250, 90, 295, "D", "B")
        self.draw_wire(90, 250, 55, 250, "D", "X")
        
        self.draw_wire(55, 25, 55, 75, "M", "G")
        self.draw_wire(55, 75, 55, 115, "G", "Z")
        self.draw_wire(55, 75, 20, 75, "G", "Q")
        
        self.draw_wire(90, 165, 55, 165, "N", "K")
        self.draw_wire(55, 165, 20, 165, "K", "Y")
        self.draw_wire(55, 165, 55, 210, "K", "C")
        
        self.draw_wire(145, 25, 180, 25, "E", "I")
        self.draw_wire(180, 25, 215, 25, "I", "S")
        self.draw_wire(215, 25, 250, 25, "S", "H")
        self.draw_wire(215, 25, 215, 75, "S", "V")
        
        self.draw_wire(145, 25, 145, 165, "E", "A")
        self.draw_wire(145, 165, 145, 250, "A", "W")
        self.draw_wire(145, 250, 145, 295, "W", "J")
        self.draw_wire(145, 250, 180, 250, "W", "P")
        
        self.draw_wire(180, 25, 180, 75, "I", "U")
        self.draw_wire(180, 75, 180, 115, "U", "F")
        
        self.draw_wire(145, 165, 180, 165, "A", "R")
        self.draw_wire(180, 165, 215, 165, "R", "L")
        
        # Circular nodes = dot
        # Rectangular nodes = dash
        self.draw_dash("O",20,25)
        self.draw_dash("M",55,25)
        self.draw_dash("T",90,25)
        
        self.draw_dot("E",145,25)
        self.draw_dot("I",180,25)
        self.draw_dot("S",215,25)
        self.draw_dot("H",250,25)
        
        self.draw_dash("Q",20,75)
        self.draw_dot("G",55,75)
        self.draw_dash("U",180,75)
        self.draw_dash("V",215,75)
        
        self.draw_dot("Z",55,115)
        self.draw_dot("F",180,115)
        
        self.draw_dash("Y",20,165)
        self.draw_dash("K",55,165)
        self.draw_dot("N",90,165)
        self.draw_dash("A",145,165)
        self.draw_dot("R",180,165)
        self.draw_dot("L",215,165)
        
        self.draw_dot("C",55,210)
        
        self.draw_dash("X",55,250)
        self.draw_dot("D",90,250)
        self.draw_dash("W",145,250)
        self.draw_dot("P",180,250)
        
        self.draw_dot("B",90,295)
        self.draw_dash("J",145,295)
        
            
    def light_node(self, letter):

        self.canvas.itemconfig(self.nodes[letter], fill=ACTIVE,
                               outline="#C8FFD0", width=3)
        
    def unlight_node(self, letter):

        self.canvas.itemconfig(self.nodes[letter], fill=NODE,
                               outline=WIRE, width=2)
        
    def light_line(self, parent, child):

        line = self.lines[(parent, child)]

        self.canvas.itemconfig(line, fill=ACTIVE, width=5)
        
    def unlight_line(self, parent, child):

        self.canvas.itemconfig(self.lines[(parent, child)],
                               fill=WIRE, width=3)    
        
    def reset_tree(self):

        for letter in self.nodes:
            self.unlight_node(letter)
    
        for parent, child in self.lines:
            self.unlight_line(parent, child)
            
    def flash_node(self, letter, count=0):
    
        item = self.nodes[letter]
    
        if count >= 6:
            self.canvas.itemconfig(item, fill=ACTIVE) 
            return
    
        color = ACTIVE if count % 2 == 0 else NODE
    
        self.canvas.itemconfig(item, fill=color)
        self.root.after(100,
            lambda: self.flash_node(letter, count + 1))
            
    def update_mode(self):

        if self.mode.get() == "encode":
            self.input_section.pack(padx=15, pady=5, before=self.tree_section)
            self.output_section.pack(padx=15, pady=12, after=self.tree_section)
            self.buttons.pack(pady=5)
            self.tap_button.pack_forget()
            self.decode_clear.pack_forget()
            self.decode_hint.pack_forget()
        else:
            self.input_section.pack_forget()
            self.output_section.pack_forget()
            self.output_section.pack(before=self.tree_section, padx=15, pady=5)
            self.buttons.pack_forget()
            self.tap_button.pack(pady=10)
            self.decode_clear.pack(pady=(5, 0))
            self.decode_hint.pack(anchor="w", padx=8, pady=(5, 2))
            
    def finish_letter(self):

        if self.current_morse == "":
            return
    
        if self.current_morse in from_morse:
    
            letter = from_morse[self.current_morse]
    
            self.output_box.config(state="normal")
            self.output_box.insert("end", letter)
            self.output_box.config(state="disabled")

        self.current_morse = ""
        self.reset_tree()
        self.pause_job = None
            
    def start_press(self, event):
       self.press_time = time.time()
       
    def end_press(self, event):
        duration = time.time() - self.press_time
       # Maximum press duration (seconds) to count as a dot.
       # Increase if users have trouble making short presses (0.3).
        if duration < 0.3:
            symbol = "."
        else:
            symbol = "-"
    
        self.current_morse += symbol

        if self.pause_job is not None:
            self.root.after_cancel(self.pause_job)
 
        self.pause_job = self.root.after(1200, self.finish_letter)  
        path = get_path(self.current_morse)
        self.show_decode_path(path)
        
                # Wait 1.2 seconds before considering the
                # current Morse sequence finished.
        
    def space_press(self, event):
        
        if self.mode.get() != "decode":
            return
        
        if self.key_down:
            return

        self.key_down = True
        self.tap_button.config(relief="sunken")
        self.start_press(event)
        
    def space_release(self, event):
        
        if self.mode.get() != "decode":
            return
        
        self.key_down = False
        self.tap_button.config(relief="raised")
        self.end_press(event)
        
    def decode_space(self, event=None):

        if self.current_morse != "":
            self.finish_letter()
    
        self.output_box.config(state="normal")
        text = self.output_box.get("1.0", "end-1c")
    
        if text and not text.endswith(" "):
            self.output_box.insert(tk.END, " ")
    
        self.output_box.config(state="disabled")
    
        return "break"
    
    def show_decode_path(self, path):

        self.reset_tree()

        for i, letter in enumerate(path):
            self.light_node(letter)
            if i > 0:
                self.light_line(path[i-1], letter)
            
    def animate_path(self, path, step=0, callback=None):
        # Animates the path taken through the Morse tree
        # for one letter.
        if step == 0:
            self.reset_tree()
            
        if step >= len(path):
            if path:    
                self.flash_node(path[-1])
            if callback:
                self.root.after(700, callback)
    
            return
    
        current = path[step]
    
        if step > 0:
            parent = path[step - 1]
            self.light_line(parent, current)
        
        self.light_node(current) 
        self.root.after(400,
        lambda: self.animate_path(path, step + 1, callback))
        # 400 is the animation speed.
        # Lower = faster animation.
        # Higher = slower animation.
             
    def animate_text(self, text):
        # Converts an entire sentence into Morse,
        # animating one letter at a time.
        letters = []
    
        for char in text:
            if char == " ":
                letters.append(None)
            elif char in to_morse:
                letters.append(char)

        def next_letter(index):
            if index >= len(letters):
    
                self.animating = False
                self.reset_tree()
    
                return
    
            letter = letters[index]
    
            if letter is None:

                self.output_box.config(state="normal")
                self.output_box.insert(tk.END, " / ")
                self.output_box.config(state="disabled")
            
                self.root.after(700, lambda: next_letter(index+1))
            
                return
    
            code = to_morse[letter]

            self.output_box.config(state="normal")

            if self.output_box.get("1.0", "end-1c"):
                self.output_box.insert(tk.END, " ")
            
            self.output_box.insert(tk.END, code)
            
            self.output_box.config(state="disabled")

            path = get_path(code)

            def finished():
 
                next_letter(index+1)
   
            self.animate_path(path, callback=finished)
    
        next_letter(0)
            
    def start_animation(self, event=None):

        if self.animating:
            return

        text = self.input_box.get("1.0", "end-1c").upper()

        if text == "":
            return

        self.animating = True
        self.output_box.config(state="normal")
        self.output_box.delete("1.0", tk.END)
        self.output_box.config(state="disabled")
        self.animate_text(text)
        
    def run_from_text(self, event):
    
        self.start_animation()
    
        return "break"
            
    def clear(self):
        # Clears the input, output and reset the Morse tree
        self.animating = False
        self.input_box.delete("1.0", tk.END)
        self.output_box.delete("1.0", tk.END)
        self.reset_tree()
            
    def clear_decode(self):

        self.current_morse = ""
    
        if self.pause_job is not None:
            self.root.after_cancel(self.pause_job)
            self.pause_job = None
    
        self.output_box.config(state="normal")
        self.output_box.delete("1.0", tk.END)
        self.output_box.config(state="disabled")
        self.reset_tree()

if __name__ == "__main__":

    root = tk.Tk()         # Start the application.
    app = MorseGUI(root)   # This code only runs when this file is executed directly.
    root.mainloop()