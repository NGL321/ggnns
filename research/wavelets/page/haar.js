/* Haar's wavelets: sums and differences of two, then again of the sums. */
function haarBasis(size) {
  if (size === 1) return [[1]];
  const half = haarBasis(size / 2);
  const root = Math.SQRT1_2;
  const sums = half.map((row) => row.flatMap((value) => [value * root, value * root]));
  const differences = half.map((_, i) => [...Array(size)].map((__, j) => (j === 2 * i ? root : j === 2 * i + 1 ? -root : 0)));
  return [...sums, ...differences];
}

/* 0 for the sum of all, 1 for halves, 2 for quarters, ... */
const levelOf = (row) => (row ? Math.floor(Math.log2(row)) + 1 : 0);

const weigh = (basis, amounts) => basis[0].map((_, i) => basis[0].map((__, j) => basis.reduce((sum, row, k) => sum + amounts[k] * row[i] * row[j], 0)));
const through = (matrix, values) => matrix.map((row) => row.reduce((sum, weight, j) => sum + weight * values[j], 0));
