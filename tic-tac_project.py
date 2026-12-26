import tkinter as tk
from tkinter import messagebox
BG_COLOR = "#212121"        
BOARD_BG = "#1ABC9C"         
LINE_COLOR = "#16A085"      
TEXT_COLOR = "#E0E0E0"       
ACCENT_COLOR = "#1ABC9C"     
SELECT_BG = "#333333"        
WIN_LINES = [(0, 1, 2), (3, 4, 5), (6, 7, 8),
             (0, 3, 6), (1, 4, 7), (2, 5, 8),
             (0, 4, 8), (2, 4, 6)]
class TicTacToeGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Tic-Tac-Toe AI")
        self.root.configure(bg=BG_COLOR)
        self.root.resizable(False, False)
 
        # Game Variables
        self.board = [' '] * 9
        self.current_player = 'X'
        self.human_player = 'X'
        self.ai_player = 'O'
        self.game_over = False
        self.ai_job = None
        self.setup_ui()
        self.highlight_selection()
        self.reset_game()
    def setup_ui(self):
        #TOP FRAME (Player Selection)
        top_frame = tk.Frame(self.root, bg=BG_COLOR, pady=15)
        top_frame.pack(fill=tk.X)
        self.btn_x = tk.Button(top_frame, text="✕", font=("Arial", 18, "bold"),
                               bg=SELECT_BG, fg=TEXT_COLOR, width=8, bd=0,
                               command=lambda: self.select_player('X'))
        self.btn_x.pack(side=tk.LEFT, padx=40) 
        self.btn_o = tk.Button(top_frame, text="◯", font=("Arial", 18, "bold"),
                               bg=SELECT_BG, fg=TEXT_COLOR, width=8, bd=0,
                               command=lambda: self.select_player('O'))
        self.btn_o.pack(side=tk.RIGHT, padx=40)
        # Status Text
        self.status_label = tk.Label(self.root, text="Start game or select player",
                                     font=("Arial", 12), bg=BG_COLOR, fg=TEXT_COLOR)
        self.status_label.pack(pady=5)
        # --- CENTER FRAME (Game Board) ---
        # Frame uses LINE_COLOR so the gaps between cells show as grid lines
        board_frame = tk.Frame(self.root, bg=LINE_COLOR, padx=10, pady=10)
        board_frame.pack(padx=20)
        self.buttons = []
        for i in range(9):
            btn = tk.Button(board_frame, text="", font=("Arial", 40, "bold"),
                            width=3, height=1, bg=BOARD_BG, fg=BG_COLOR,
                            bd=0, activebackground=BOARD_BG, activeforeground=BG_COLOR,
                            command=lambda i=i: self.on_click(i))
            row, col = divmod(i, 3)
            btn.grid(row=row, column=col, padx=4, pady=4)
            self.buttons.append(btn) 
        #  BOTTOM FRAME (Restart) 
        bottom_frame = tk.Frame(self.root, bg=BG_COLOR, pady=20)
        bottom_frame.pack(fill=tk.X)
        restart_btn = tk.Button(bottom_frame, text="Restart game", font=("Arial", 12),
                                bg=BG_COLOR, fg=ACCENT_COLOR, bd=0,
                                activebackground=BG_COLOR, activeforeground="white",
                                command=self.reset_game)
        restart_btn.pack()
    #  PLAYER SELECTION 
    def highlight_selection(self):
        self.btn_x.config(bg=SELECT_BG, fg=TEXT_COLOR)
        self.btn_o.config(bg=SELECT_BG, fg=TEXT_COLOR)
        active = self.btn_x if self.human_player == 'X' else self.btn_o
        active.config(bg=ACCENT_COLOR, fg=BG_COLOR)
    def select_player(self, player):
        # Allowed at any time — switching side simply starts a new game
        self.human_player = player
        self.ai_player = 'O' if player == 'X' else 'X'
        self.highlight_selection()
        self.reset_game()
        #  GAME FLOW 
    def cancel_ai(self):
        if self.ai_job is not None:
            self.root.after_cancel(self.ai_job)
            self.ai_job = None 
    def schedule_ai(self):
        self.cancel_ai()
        self.status_label.config(text="AI is thinking...")
        self.ai_job = self.root.after(500, self.ai_turn)
    def reset_game(self):
        self.cancel_ai()  # stop a pending AI move from the previous game
        self.board = [' '] * 9
        self.current_player = 'X'  # X always starts
        self.game_over = False
        for btn in self.buttons:
            btn.config(text="", state=tk.NORMAL, bg=BOARD_BG)
        if self.human_player == 'X':
            self.status_label.config(text="Your turn (X)")
        else:
            self.schedule_ai()
    def on_click(self, index):
        if self.game_over or self.board[index] != ' ' or self.current_player != self.human_player:
            return
        self.make_move(index, self.human_player)
 
        if not self.game_over:
            self.current_player = self.ai_player
            self.schedule_ai()
    def ai_turn(self):
        self.ai_job = None
        if self.game_over or self.current_player != self.ai_player:
            return
        best_move = self.get_best_move()
        if best_move is None:
            return
        self.make_move(best_move, self.ai_player)
 
        if not self.game_over:
            self.current_player = self.human_player
            self.status_label.config(text=f"Your turn ({self.human_player})")
    def make_move(self, index, player):
        self.board[index] = player
        color = BG_COLOR if player == 'X' else "white"
        # disabledforeground keeps the mark visible after the board is disabled
        self.buttons[index].config(text=player, fg=color, disabledforeground=color)
        if self.check_winner(self.board, player):
            self.game_over = True
            msg = "You win!" if player == self.human_player else "AI wins!"
            self.end_game(msg)
        elif ' ' not in self.board:
            self.game_over = True
            self.end_game("It's a Draw!")
    def end_game(self, msg):
        self.status_label.config(text=msg)
        self.disable_board()
        messagebox.showinfo("Game Over", msg)
    def disable_board(self):
        for btn in self.buttons:
            btn.config(state=tk.DISABLED)
    #  AI LOGIC (MINIMAX) 
    @staticmethod
    def check_winner(board, player):
        return any(board[a] == board[b] == board[c] == player for a, b, c in WIN_LINES)
    def get_best_move(self):
        best_score = -float('inf')
        best_move = None
        board = self.board[:]  
        for i in range(9):
            if board[i] == ' ':
                board[i] = self.ai_player
                score = self.minimax(board, 0, False)
                board[i] = ' '
                if score > best_score:
                    best_score = score
                    best_move = i
        return best_move
    def minimax(self, board, depth, is_maximizing):
        if self.check_winner(board, self.ai_player):
            return 10 - depth
        if self.check_winner(board, self.human_player):
            return depth - 10
        if ' ' not in board:
            return 0
 
        if is_maximizing:
            best = -float('inf')
            for i in range(9):
                if board[i] == ' ':
                    board[i] = self.ai_player
                    best = max(best, self.minimax(board, depth + 1, False))
                    board[i] = ' '
            return best
        else:
            best = float('inf')
            for i in range(9):
                if board[i] == ' ':
                    board[i] = self.human_player
                    best = min(best, self.minimax(board, depth + 1, True))
                    board[i] = ' '
            return best
if __name__ == "__main__":
    root = tk.Tk()
    app = TicTacToeGUI(root)
    root.mainloop()