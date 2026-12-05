#pragma once

#include <stdint.h>
#include <stdbool.h>

/* ISM Keyboard 40% — ortholinear Planck-style 4×12 */
#define MATRIX_ROWS 4
#define MATRIX_COLS 12

void matrix_init(void);
void matrix_scan(uint8_t out[MATRIX_ROWS]);
void matrix_scan_full(uint16_t out[MATRIX_ROWS]);
