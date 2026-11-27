import contextlib
import io
import unittest
from decimal import Decimal
from fractions import Fraction

import pygame

from dronesim.main import (
    GRID_COLOR,
    World,
    draw_grid,
    parse_args,
    positive_integer_check,
)


class PositiveIntegerCheckTests(unittest.TestCase):
    def test_accepts_positive_whole_values_across_input_types(self):
        valid_values = (
            1,
            3,
            3.0,
            "3",
            " +3 ",
            b"3",
            bytearray(b"3"),
            Decimal(3),
            Fraction(6, 2),
            10**30 + 1,
        )

        for value in valid_values:
            with self.subTest(value=value):
                self.assertIs(positive_integer_check(value), True)

    def test_returns_false_for_invalid_values_without_raising(self):
        invalid_values = (
            0,
            -1,
            0.0,
            -1.0,
            1.5,
            True,
            False,
            "0",
            "-1",
            "1.5",
            "3.0",
            "",
            "bad",
            None,
            [],
            {},
            float("nan"),
            float("inf"),
            float("-inf"),
            Decimal("1.5"),
            Fraction(3, 2),
            complex(3, 0),
        )

        for value in invalid_values:
            with self.subTest(value=value):
                self.assertIs(positive_integer_check(value), False)


class WorldDimensionTests(unittest.TestCase):
    def test_cli_defaults_to_ten_by_ten(self):
        args = parse_args([])

        self.assertEqual((args.width, args.height), (10, 10))
        self.assertEqual(args.cell_side, 32)

    def test_cli_accepts_independent_dimensions(self):
        args = parse_args(
            ["--width", "13", "--height", "7", "--cell-side", "24"]
        )

        self.assertEqual((args.width, args.height), (13, 7))
        self.assertEqual(args.cell_side, 24)

    def test_cli_defaults_unspecified_dimension_independently(self):
        args = parse_args(["--width", "13"])

        self.assertEqual((args.width, args.height), (13, 10))

    def test_cli_rejects_non_positive_or_non_integer_dimensions(self):
        for option in ("--width", "--height", "--cell-side"):
            for value in ("0", "-1", "1.5", "3.0", "bad", "nan", "inf", ""):
                with (
                    self.subTest(option=option, value=value),
                    contextlib.redirect_stderr(io.StringIO()),
                    self.assertRaises(SystemExit) as error,
                ):
                    parse_args([option, value])

                self.assertEqual(error.exception.code, 2)

    def test_world_normalizes_valid_dimensions_to_integers(self):
        for height, width in ((7, 13), (7.0, 13.0), ("7", "13")):
            with self.subTest(height=height, width=width):
                world = World(height=height, width=width)

                self.assertIs(type(world.height), int)
                self.assertIs(type(world.width), int)
                self.assertEqual((world.height, world.width), (7, 13))
                self.assertTrue(world.contains((12, 6)))
                self.assertFalse(world.contains((13, 6)))

    def test_world_rejects_invalid_dimensions_in_either_axis(self):
        invalid_values = (0, -1, 1.5, True, "0", "1.5", "bad", None, float("inf"))

        for value in invalid_values:
            for height, width in ((value, 1), (1, value)):
                with self.subTest(height=height, width=width), self.assertRaises(
                    ValueError
                ):
                    World(height=height, width=width)


class GridRenderingTests(unittest.TestCase):
    def test_horizontal_grid_lines_span_rectangular_world_width(self):
        cell_side = 32
        world = World(height=7, width=13)
        surface = pygame.Surface((world.width * cell_side, world.height * cell_side))

        draw_grid(surface, world, cell_side)

        pixel_x = world.height * cell_side + 10
        self.assertEqual(surface.get_at((pixel_x, cell_side)), GRID_COLOR)
