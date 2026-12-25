/* Complex numbers are pairs. A plain number stands for one without an imaginary part. */
const pair = (one) => (Array.isArray(one) ? one : [one, 0]);
const plus = (a, b) => [a[0] + b[0], a[1] + b[1]];
const times = (a, b) => [a[0] * b[0] - a[1] * b[1], a[0] * b[1] + a[1] * b[0]];
const size = (one) => Math.hypot(...pair(one));
const angle = (one) => Math.atan2(pair(one)[1], pair(one)[0]);
const power = (one, times) => {
  if (times === 0) return [1, 0];
  const [far, turn] = [size(one) ** times, angle(one) * times];
  return [far * Math.cos(turn), far * Math.sin(turn)];
};
const choose = (n, k) => (k === 0 ? 1 : (choose(n, k - 1) * (n - k + 1)) / k);

/* What one step does: x becomes x − Lx. */
const stepOf = (value) => plus([1, 0], [-pair(value)[0], -pair(value)[1]]);

const short = (number) => String(Math.round(number * 100) / 100).replace("-", "−");

/* Such as 1, −i or 0.5 + 0.87i. */
function say(one) {
  const [real, imaginary] = pair(one).map((part) => Math.round(part * 100) / 100);
  if (!imaginary) return short(real);
  const turned = Math.abs(imaginary) === 1 ? "i" : `${short(Math.abs(imaginary))}i`;
  if (!real) return (imaginary < 0 ? "−" : "") + turned;
  return `${short(real)} ${imaginary < 0 ? "−" : "+"} ${turned}`;
}
