"""
barrier.py - Destructible barriers for the Space Invaders game.

Requirement: "The four green barriers should diminish every time they
are shot by both the invaders and the defender/player."
"""

import random

# ----------------------------
# Barrier constants
# ----------------------------
CELL_SIZE = 10          # each barrier is built from small 10x10 blocks
BARRIER_COLS = 7        # grid width in blocks
BARRIER_ROWS = 5        # grid height in blocks
BARRIER_COLOUR = (0, 200, 0)   # green


class Barrier:
    """One destructible barrier made of a grid of small blocks."""

    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = BARRIER_COLS * CELL_SIZE
        self.height = BARRIER_ROWS * CELL_SIZE

        # Start with every cell filled with a block.
        # The grid is a list of rows, each row a list of columns.
        self.grid = [[1] * BARRIER_COLS for _ in range(BARRIER_ROWS)]

        # Carve a notch out of the bottom middle (classic bunker shape).
        for row in range(3, BARRIER_ROWS):
            self.grid[row][3] = 0

    # ----------------------------
    # Collision detection
    # ----------------------------
    def hit_by(self, bullet):
        """Check a bullet (needs .x, .y, .width, .height) against this barrier.

        Returns True and carves a blast area if the bullet hits a
        surviving block. Returns False if the bullet misses completely
        or the barrier is already destroyed.
        """
        for row in range(BARRIER_ROWS):
            for col in range(BARRIER_COLS):
                if self.grid[row][col] == 1:
                    # Top-left corner of this block on the screen
                    block_x = self.x + col * CELL_SIZE
                    block_y = self.y + row * CELL_SIZE

                    # AABB overlap test between bullet and block
                    if (bullet.x < block_x + CELL_SIZE and
                            bullet.x + bullet.width > block_x and
                            bullet.y < block_y + CELL_SIZE and
                            bullet.y + bullet.height > block_y):
                        self.apply_damage(col, row)
                        return True
        return False

    # ----------------------------
    # Destruction
    # ----------------------------
    def apply_damage(self, col, row):
        """Remove a small ragged blast area around the impact cell.

        The centre cell is always destroyed; the surrounding ring of
        cells is destroyed at random, so every shot leaves a slightly
        different hole - this is how the barrier "diminishes".
        """
        self.grid[row][col] = 0

        for r in range(row - 1, row + 2):
            for c in range(col - 1, col + 2):
                # Stay inside the grid bounds
                if 0 <= r < BARRIER_ROWS and 0 <= c < BARRIER_COLS:
                    if random.random() < 0.6:      # 60% chance outer cells break
                        self.grid[r][c] = 0

    # ----------------------------
    # Helper methods (also used by the tests)
    # ----------------------------
    def blocks_remaining(self):
        """Count how many blocks are still standing."""
        return sum(cell for row in self.grid for cell in row)

    def is_destroyed(self):
        """True when every block has been shot away."""
        return self.blocks_remaining() == 0

    # ----------------------------
    # Drawing
    # ----------------------------
    def draw(self, window):
        """Draw one green rectangle for every surviving block."""
        for row in range(BARRIER_ROWS):
            for col in range(BARRIER_COLS):
                if self.grid[row][col] == 1:
                    block_rect = (
                        self.x + col * CELL_SIZE,
                        self.y + row * CELL_SIZE,
                        CELL_SIZE,
                        CELL_SIZE,
                    )
                    pygame_draw_rect(window, BARRIER_COLOUR, block_rect)


def pygame_draw_rect(window, colour, rect):
    """Small wrapper so this module only needs pygame at draw time."""
    import pygame
    pygame.draw.rect(window, colour, rect)