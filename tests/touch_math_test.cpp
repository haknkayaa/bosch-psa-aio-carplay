// Exact reproduction and verification of the Bosch DiPo touch transform.
// THIS IS NOT BOSCH SOFTWARE; it isolates the published source expression in a standalone test.
// Source: spi_tclDiPOTouchInputAdapterImpl.cpp, bSendTouchEvent()
//   t_Float fxCoordinate = static_cast<t_Float>(s32XCoordinate / m_u32Width);
// Types (ai_spi/.../Common/BaseTypes.h): t_S32 = int32_t, t_U32 = uint32_t, t_Float = float, t_U16 = uint16_t
#include <cstdint>
#include <cstdio>
#include <cassert>

typedef int32_t  t_S32;
typedef uint32_t t_U32;
typedef uint16_t t_U16;
typedef float    t_Float;
static const t_U16 u16MaxSixteenBitvalue = 32767;

// Published Bosch expression (verbatim):
static t_U16 bosch_x(t_S32 s32XCoordinate, t_U32 m_u32Width) {
    t_Float fxCoordinate = static_cast<t_Float>(s32XCoordinate / m_u32Width); // INTEGER division!
    return (t_U16)(fxCoordinate * (t_Float)u16MaxSixteenBitvalue);
}
// Intended behaviour (float division):
static t_U16 fixed_x(t_S32 s32XCoordinate, t_U32 m_u32Width) {
    t_Float fxCoordinate = static_cast<t_Float>(s32XCoordinate) / static_cast<t_Float>(m_u32Width);
    return (t_U16)(fxCoordinate * (t_Float)u16MaxSixteenBitvalue);
}

int main() {
    const t_U32 W = 800;
    printf("x\tBosch\tCorrect(float)\n");
    int xs[] = {0, 1, 100, 399, 400, 640, 799, 800};
    for (int i = 0; i < 8; i++)
        printf("%d\t%u\t%u\n", xs[i], bosch_x(xs[i], W), fixed_x(xs[i], W));

    // 1) Every in-range touch (0 <= x < W) yields 0 under the Bosch expression.
    for (t_S32 x = 0; x < (t_S32)W; x++)
        assert(bosch_x(x, W) == 0 && "Bosch expression must be 0 for every in-range x");
    // 2) Screen centre (400) should be ~16383 but Bosch gives 0.
    assert(fixed_x(400, W) > 16000 && fixed_x(400, W) < 16767);
    assert(bosch_x(400, W) == 0);
    // 3) At x == W the Bosch result jumps to 32767 (1/1).
    assert(bosch_x(800, W) == 32767);
    // 4) Signed/unsigned mix: negative x becomes a huge unsigned quotient (documented).
    t_S32 neg = -1; t_U32 r = (t_U32)neg / W;
    printf("negative example: (-1)/%u = %u (unsigned wrap)\n", W, r);

    printf("\nRESULT: the Bosch expression performs INTEGER division; every touch in\n");
    printf("0..W-1 collapses to x=0 (left edge). Correct behaviour needs float division.\n");
    printf("ALL ASSERTIONS PASSED.\n");
    return 0;
}
