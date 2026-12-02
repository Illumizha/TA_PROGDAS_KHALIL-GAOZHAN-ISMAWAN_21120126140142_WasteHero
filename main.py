import tkinter as tk
from game import WasteHeroGame

if __name__ == "__main__":
    root = tk.Tk()
    app = WasteHeroGame(root)
    root.mainloop()