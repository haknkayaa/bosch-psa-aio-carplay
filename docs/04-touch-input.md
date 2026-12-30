# 04 — Touch input transform (and a verified integer-division defect)

CarPlay touch events are normalized and sent to the phone as a HID report by
`ai_spi/.../DiPo/AdapterPlugins/src/spi_tclDiPOTouchInputAdapterImpl.cpp`,
`bSendTouchEvent()`.

## Where the sizing comes in

`vSetTouchProperty(screen_height, screen_width)` (:184) stores the projection
resolution into `m_u32Width` / `m_u32Height`. Those are then used to normalize
every touch to a 16-bit range before sending.

## The defect (verify-don't-trust-the-comment)

The published expression (:256) is:

```c
t_Float fxCoordinate = static_cast<t_Float>(rfcorTouchCoordinates.s32XCoordinate / m_u32Width);
t_U16   u16xCoordinate = (t_U16)(fxCoordinate * (t_Float)u16MaxSixteenBitvalue); // 32767
```

Types (`ai_spi/components/generic/Common/BaseTypes.h`):
`t_S32 = int32_t`, `t_U32 = uint32_t`, `t_Float = float`.
`s32XCoordinate` is `t_S32`.

The division `s32XCoordinate / m_u32Width` is evaluated **before** the `float` cast,
so it is **integer division** (and a signed/unsigned mix — the signed operand is
converted to unsigned). For any in-range coordinate `0 ≤ x < width`, the quotient is
**0**; only at `x == width` does it jump to 1. So, as written, **every in-range touch
collapses to x = 0 (the left edge).**

`tests/touch_math_test.cpp` reproduces the exact expression and asserts this:

```
x     Bosch   Correct(float)
0     0       0
100   0       4095
400   0       16383     <- screen centre: correct ~16383, Bosch 0
799   0       32726
800   32767   32767     <- only jumps at x == width
```

### Caveats

- This is the **published OSS** expression. Whether the **shipped AIO binary** carries
  the same code is **unknown** — vendors routinely patch between the OSS drop and
  release. Do not assume the production unit has broken touch.
- This defect does **not** by itself explain or change the full-screen question. It is
  included because this project treats *comments and assumptions as hypotheses to be
  verified against code and tests* — and here the code contradicts a naive reading.

## Touch and the display size are coupled

Because touch is normalized against `m_u32Width/m_u32Height`, the touch resolution must
match the CarPlay rendering resolution. If a full-width change set the destination
rectangle wider without updating the touch properties, taps would land in the wrong
place. The simulator's `touch_map` demonstrates that the same panel point maps to
different phone pixels under different source/destination settings
(`tests/test_touch_map.py`).
