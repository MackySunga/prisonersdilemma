import tkinter as tk
from tkinter import messagebox, simpledialog, filedialog
import random
import csv

# Safe import of matplotlib
try:
    import matplotlib.pyplot as plt
    HAS_MPL = True
except ImportError:
    HAS_MPL = False


class PrisonersDilemmaGame:
    """Prisoner's Dilemma Tkinter App with Axelrod Tournament,
    Altruism, and Reciprocity support."""

    STRATEGIES = ["Always Cooperate", "Always Defect", "Tit-for-Tat", "Random"]

    def __init__(self, root):
        self.root = root
        self.root.title("Prisoner's Dilemma (Axelrod Tournament + Altruism/Reciprocity)")
        self.root.geometry("1150x800")

        # Game state
        self.p1_choice = None
        self.p2_choice = None
        self.p1_score = 0
        self.p2_score = 0
        self.round_history = []
        self.tournament_results = []
        self.tournament_scores = {}

        # Player strategies + altruism/reciprocity
        self.p1_strategy = tk.StringVar(value="Human")
        self.p2_strategy = tk.StringVar(value="Human")
        self.p1_altruism = tk.DoubleVar(value=0.0)
        self.p2_altruism = tk.DoubleVar(value=0.0)
        self.p1_recip = tk.DoubleVar(value=0.0)
        self.p2_recip = tk.DoubleVar(value=0.0)

        # Build UI
        self._build_ui()

    # ---------------- UI BUILD ---------------- #
    def _build_ui(self):
        # Player 1
        frame1 = tk.LabelFrame(self.root, text="Player 1", padx=20, pady=20)
        frame1.pack(side="left", fill="y", padx=20, pady=20)

        tk.Label(frame1, text="Choose Strategy:", font=("Arial", 12)).pack(pady=5)
        tk.OptionMenu(frame1, self.p1_strategy, "Human", *self.STRATEGIES).pack(pady=5)

        tk.Label(frame1, text="Altruism (0-1)").pack()
        tk.Scale(frame1, from_=0, to=1, resolution=0.1, orient="horizontal",
                 variable=self.p1_altruism).pack(pady=5)

        tk.Label(frame1, text="Reciprocity (0-1)").pack()
        tk.Scale(frame1, from_=0, to=1, resolution=0.1, orient="horizontal",
                 variable=self.p1_recip).pack(pady=5)

        self.p1_label = tk.Label(frame1, text="Choose:", font=("Arial", 12))
        self.p1_label.pack(pady=10)

        self.p1_coop_btn = tk.Button(frame1, text="Cooperate", width=12,
                                     command=lambda: self.make_choice(1, "C"))
        self.p1_coop_btn.pack(pady=5)

        self.p1_def_btn = tk.Button(frame1, text="Defect", width=12,
                                    command=lambda: self.make_choice(1, "D"))
        self.p1_def_btn.pack(pady=5)

        # Player 2
        frame2 = tk.LabelFrame(self.root, text="Player 2", padx=20, pady=20)
        frame2.pack(side="right", fill="y", padx=20, pady=20)

        tk.Label(frame2, text="Choose Strategy:", font=("Arial", 12)).pack(pady=5)
        tk.OptionMenu(frame2, self.p2_strategy, "Human", *self.STRATEGIES).pack(pady=5)

        tk.Label(frame2, text="Altruism (0-1)").pack()
        tk.Scale(frame2, from_=0, to=1, resolution=0.1, orient="horizontal",
                 variable=self.p2_altruism).pack(pady=5)

        tk.Label(frame2, text="Reciprocity (0-1)").pack()
        tk.Scale(frame2, from_=0, to=1, resolution=0.1, orient="horizontal",
                 variable=self.p2_recip).pack(pady=5)

        self.p2_label = tk.Label(frame2, text="Waiting...", font=("Arial", 12))
        self.p2_label.pack(pady=10)

        self.p2_coop_btn = tk.Button(frame2, text="Cooperate", width=12,
                                     command=lambda: self.make_choice(2, "C"))
        self.p2_def_btn = tk.Button(frame2, text="Defect", width=12,
                                    command=lambda: self.make_choice(2, "D"))
        self.p2_coop_btn.pack(pady=5)
        self.p2_def_btn.pack(pady=5)

        # Center
        self.center_frame = tk.Frame(self.root)
        self.center_frame.pack(expand=True, fill="both")

        self.result_label = tk.Label(self.center_frame, text="Round Results Here",
                                     font=("Arial", 14), fg="blue")
        self.result_label.pack(pady=10)

        self.score_label = tk.Label(self.center_frame, text="Scores: P1 = 0 | P2 = 0",
                                    font=("Arial", 12))
        self.score_label.pack(pady=10)

        self.history_box = tk.Text(self.center_frame, width=120, height=22, state="disabled")
        self.history_box.pack(pady=10)

        self.next_round_btn = tk.Button(self.center_frame, text="Next Round",
                                        command=self.ask_next_round, state="disabled")
        self.next_round_btn.pack(pady=5)

        self.auto_play_btn = tk.Button(self.center_frame, text="Auto-Play (Match)",
                                       command=self.auto_play)
        self.auto_play_btn.pack(pady=5)

        self.tournament_btn = tk.Button(self.center_frame, text="Run Tournament",
                                        command=self.run_tournament)
        self.tournament_btn.pack(pady=5)

        self.export_btn = tk.Button(self.center_frame, text="Export Tournament Results (CSV)",
                                    command=self.export_results, state="disabled")
        self.export_btn.pack(pady=5)

        self.reset_btn = tk.Button(self.center_frame, text="Reset Game",
                                   command=self.reset_game, state="disabled")
        self.reset_btn.pack(pady=5)

    # ---------------- GAME LOGIC ---------------- #
    def make_choice(self, player, choice):
        if player == 1:
            self.p1_choice = choice
            self.p1_label.config(text=f"Player 1 chose: {choice}")
            self.p1_coop_btn.config(state="disabled")
            self.p1_def_btn.config(state="disabled")
            if self.p2_strategy.get() != "Human":
                self.p2_choice = self.get_move_with_reciprocity(
                    self.p2_strategy.get(), self.round_history, self.p2_recip.get(), is_p1=False
                )
                self.p2_label.config(text=f"P2 chose: {self.p2_choice}")
                self.resolve_round()
        else:
            if self.p2_strategy.get() == "Human":
                self.p2_choice = choice
                self.p2_label.config(text=f"Player 2 chose: {choice}")
                self.p2_coop_btn.config(state="disabled")
                self.p2_def_btn.config(state="disabled")

        if self.p1_choice and self.p2_choice:
            self.resolve_round()

    def get_move_with_reciprocity(self, strategy, history, reciprocity, is_p1=True):
        base = self.get_strategy_move(strategy, history, 0 if is_p1 else 1)
        if not history or strategy == "Human":
            return base
        opponent_last = history[-1][1] if is_p1 else history[-1][0]
        if opponent_last == "C" and random.random() < reciprocity:
            return "C"
        if opponent_last == "D" and random.random() < reciprocity:
            return "D"
        return base

    def apply_altruism(self, p1_pts, p2_pts):
        a1, a2 = self.p1_altruism.get(), self.p2_altruism.get()
        new_p1 = p1_pts * (1 - a1) + p2_pts * a1
        new_p2 = p2_pts * (1 - a2) + p1_pts * a2
        return new_p1, new_p2

    def resolve_round(self):
        c1, c2 = self.p1_choice, self.p2_choice
        if c1 == "C" and c2 == "C":
            p1_pts, p2_pts = 3, 3
        elif c1 == "C" and c2 == "D":
            p1_pts, p2_pts = 0, 5
        elif c1 == "D" and c2 == "C":
            p1_pts, p2_pts = 5, 0
        else:
            p1_pts, p2_pts = 1, 1
        p1_pts, p2_pts = self.apply_altruism(p1_pts, p2_pts)

        self.p1_score += p1_pts
        self.p2_score += p2_pts

        self.result_label.config(text=f"Round Result: P1={c1}, P2={c2} | "
                                      f"Points: P1+{p1_pts:.1f}, P2+{p2_pts:.1f}")
        self.score_label.config(text=f"Scores: P1 = {self.p1_score:.1f} | "
                                     f"P2 = {self.p2_score:.1f}")

        self.round_history.append((c1, c2, p1_pts, p2_pts))
        self.history_box.config(state="normal")
        self.history_box.insert("end", f"P1: {c1}, P2: {c2} -> "
                                       f"P1+{p1_pts:.1f}, P2+{p2_pts:.1f}\n")
        self.history_box.config(state="disabled")

        self.next_round_btn.config(state="normal")

    # ---------------- AUTO PLAY ---------------- #
    def auto_play(self):
        rounds = simpledialog.askinteger("Auto-Play", "How many rounds?", initialvalue=20, minvalue=1)
        if not rounds:
            return
        self.disable_manual_buttons()
        for _ in range(rounds):
            self.p1_choice = self.get_move_with_reciprocity(self.p1_strategy.get(),
                                                            self.round_history, self.p1_recip.get(), is_p1=True)
            self.p2_choice = self.get_move_with_reciprocity(self.p2_strategy.get(),
                                                            self.round_history, self.p2_recip.get(), is_p1=False)
            self.resolve_round()
        self.end_game()

    # ---------------- TOURNAMENT ---------------- #
    def run_tournament(self):
        rounds = simpledialog.askinteger("Tournament", "Rounds per match?", initialvalue=50, minvalue=1)
        if not rounds:
            return
        self.disable_manual_buttons()
        self.tournament_results = []
        scores = {s: 0 for s in self.STRATEGIES}
        for s1 in self.STRATEGIES:
            for s2 in self.STRATEGIES:
                p1_score, p2_score = self.simulate_match(s1, s2, rounds)
                scores[s1] += p1_score
                scores[s2] += p2_score
                self.tournament_results.append([s1, s2, p1_score, p2_score])
                self.history_box.config(state="normal")
                self.history_box.insert("end", f"Match {s1} vs {s2}: {p1_score:.1f} - {p2_score:.1f}\n")
                self.history_box.config(state="disabled")
        self.tournament_scores = scores
        leaderboard = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        self.history_box.config(state="normal")
        self.history_box.insert("end", "\n--- Tournament Leaderboard ---\n")
        for strat, score in leaderboard:
            self.history_box.insert("end", f"{strat}: {score:.1f}\n")
        self.history_box.config(state="disabled")
        self.export_btn.config(state="normal")
        self.reset_btn.config(state="normal")
        self.show_leaderboard_chart(leaderboard)

    def simulate_match(self, s1, s2, rounds):
        p1_score, p2_score = 0, 0
        history = []
        for _ in range(rounds):
            c1 = self.get_move_with_reciprocity(s1, history, self.p1_recip.get(), is_p1=True)
            c2 = self.get_move_with_reciprocity(s2, history, self.p2_recip.get(), is_p1=False)
            if c1 == "C" and c2 == "C":
                pts1, pts2 = 3, 3
            elif c1 == "C" and c2 == "D":
                pts1, pts2 = 0, 5
            elif c1 == "D" and c2 == "C":
                pts1, pts2 = 5, 0
            else:
                pts1, pts2 = 1, 1
            pts1, pts2 = self.apply_altruism(pts1, pts2)
            p1_score += pts1
            p2_score += pts2
            history.append((c1, c2))
        return p1_score, p2_score

    # ---------------- STRATEGY BASE ---------------- #
    def get_strategy_move(self, strat, history, idx):
        if strat == "Always Cooperate":
            return "C"
        elif strat == "Always Defect":
            return "D"
        elif strat == "Random":
            return random.choice(["C", "D"])
        elif strat == "Tit-for-Tat":
            if not history:
                return "C"
            return history[-1][1 - idx]
        return "C"

    # ---------------- CHART ---------------- #
    def show_leaderboard_chart(self, leaderboard):
        if not HAS_MPL:
            messagebox.showwarning("Matplotlib Not Installed",
                                   "Skipping chart. Install matplotlib for graphs.")
            return
        strategies = [s for s, _ in leaderboard]
        scores = [sc for _, sc in leaderboard]
        plt.figure(figsize=(8, 6))
        plt.bar(strategies, scores)
        plt.title("Tournament Leaderboard")
        plt.xlabel("Strategies")
        plt.ylabel("Total Score")
        plt.show()

    # ---------------- EXPORT ---------------- #
    def export_results(self):
        filepath = filedialog.asksaveasfilename(defaultextension=".csv",
                                                filetypes=[("CSV Files", "*.csv")],
                                                title="Save Tournament Results")
        if not filepath:
            return
        with open(filepath, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["Strategy 1", "Strategy 2", "Score P1", "Score P2"])
            for row in self.tournament_results:
                writer.writerow(row)
            writer.writerow([])
            writer.writerow(["Strategy", "Total Score"])
            for strat, score in sorted(self.tournament_scores.items(),
                                       key=lambda x: x[1], reverse=True):
                writer.writerow([strat, score])
        messagebox.showinfo("Export Complete", f"Results saved to:\n{filepath}")

    # ---------------- HELPERS ---------------- #
    def disable_manual_buttons(self):
        self.p1_coop_btn.config(state="disabled")
        self.p1_def_btn.config(state="disabled")
        self.p2_coop_btn.config(state="disabled")
        self.p2_def_btn.config(state="disabled")
        self.next_round_btn.config(state="disabled")

    def end_game(self):
        winner = "Draw!"
        if self.p1_score > self.p2_score:
            winner = "Player 1 Wins!"
        elif self.p2_score > self.p1_score:
            winner = "Player 2 Wins!"
        messagebox.showinfo("Game Over",
                            f"Final Scores:\nP1 = {self.p1_score:.1f}\n"
                            f"P2 = {self.p2_score:.1f}\nWinner: {winner}")
        self.reset_btn.config(state="normal")

    def reset_game(self):
        self.p1_choice, self.p2_choice = None, None
        self.p1_score, self.p2_score = 0, 0
        self.round_history = []
        self.tournament_results = []
        self.tournament_scores = {}
        self.p1_label.config(text="Choose:")
        self.p2_label.config(text="Waiting...")
        self.result_label.config(text="Round Results Here")
        self.score_label.config(text="Scores: P1 = 0 | P2 = 0")
        self.history_box.config(state="normal")
        self.history_box.delete("1.0", "end")
        self.history_box.config(state="disabled")
        self.p1_coop_btn.config(state="normal")
        self.p1_def_btn.config(state="normal")
        if self.p2_strategy.get() == "Human":
            self.p2_coop_btn.config(state="normal")
            self.p2_def_btn.config(state="normal")
        self.reset_btn.config(state="disabled")
        self.export_btn.config(state="disabled")

    def ask_next_round(self):
        """Ask the user if they want another round of manual play."""
        if messagebox.askyesno("Next Round", "Do you want another round?"):
            self.prepare_next_round()
        else:
            self.end_game()

    def prepare_next_round(self):
        """Reset state for the next manual round."""
        self.p1_choice, self.p2_choice = None, None
        self.p1_label.config(text="Choose:")
        self.p2_label.config(text="Waiting...")
        self.p1_coop_btn.config(state="normal")
        self.p1_def_btn.config(state="normal")

        if self.p2_strategy.get() == "Human":
            self.p2_coop_btn.config(state="normal")
            self.p2_def_btn.config(state="normal")
        else:
            self.p2_coop_btn.config(state="disabled")
            self.p2_def_btn.config(state="disabled")

        self.result_label.config(text="Waiting for next round...")
        self.next_round_btn.config(state="disabled")


if __name__ == "__main__":
    root = tk.Tk()
    game = PrisonersDilemmaGame(root)
    root.mainloop()
