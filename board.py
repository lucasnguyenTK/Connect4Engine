ROWS = 6
COLS = 7
DIRECTIONS = ((0, 1), (1, 0), (1, 1), (1, -1))  # (up, right): across, up, and both diagonals


class Board:
    """Columns count from 0 on the left, rows from 0 at the bottom."""

    def __init__(self):
        self.grid = [[None] * COLS for _ in range(ROWS)]
        self.moves = []  # the column of every drop, in order
        self.winning_lines = []  # each one a list of (row, col); empty until someone wins

    @property
    def turn(self):
        return "red" if len(self.moves) % 2 == 0 else "yellow"

    @property
    def winner(self):
        """"red", "yellow", or None if nobody has won."""
        if not self.winning_lines:
            return None
        row, col = self.winning_lines[0][0]
        return self.grid[row][col]

    @property
    def is_draw(self):
        """True if the board is full and nobody has won."""
        return self.winner is None and len(self.moves) == ROWS * COLS

    def landing_row(self, col):
        """The row a piece would land in, or None if the column is full."""
        for row in range(ROWS):
            if self.grid[row][col] is None:
                return row
        return None

    def drop(self, col):
        """Drop the current player's piece and return its row, or None if the column is full or the game is won."""
        if self.winning_lines:
            return None
        row = self.landing_row(col)
        if row is not None:
            self.grid[row][col] = self.turn
            self.moves.append(col)
            self.winning_lines = self.lines_through(row, col)
        return row

    def lines_through(self, row, col):
        """Every line of 4 or more matching pieces that includes this one."""
        color = self.grid[row][col]
        lines = []
        for up, right in DIRECTIONS:
            line = [(row, col)]
            for side in (1, -1):
                r, c = row + side * up, col + side * right
                while 0 <= r < ROWS and 0 <= c < COLS and self.grid[r][c] == color:
                    line.append((r, c))
                    r, c = r + side * up, c + side * right
            if len(line) >= 4:
                lines.append(sorted(line))
        return lines
