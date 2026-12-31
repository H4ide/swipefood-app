// Values from the Design System page in Figma, the names are the same as there.

export const colors = {
  stage: "#ECEAF4", // background of a screen
  stageForeground: "#1D1B20",
  card: "#FFFFFF",
  foreground: "#1D1B20",
  mutedForeground: "#7A7B86",
  border: "#E2DFEC",
  borderStrong: "#CCCDD7", // inputs and steppers
  focus: "#9E74DC", // selected input
  overlay: "#1D1B2073", // behind a panel, the last two digits are opacity
  danger: "#F66565",

  // main buttons, small buttons
  primary: "#5D3B91",
  primaryStrong: "#4A2E75", // pressed
  primaryForeground: "#FFFFFF",
  secondary: "#E9E7F2",
  accent: "#E9E7F2",
  accentForeground: "#5D3B91",

  // empty picture, hint in an input
  placeholder: "#E9E7F2",
  placeholderForeground: "#A2A4AF",

  // loading
  skeleton: "#E2DFEE",
  skeletonHighlight: "#F6F5FB",

  toast: "#1D1B20",
  toastForeground: "#FFFFFF",

  appBar: "#5D3B91",
  appBarForeground: "#FFFFFF",

  // bottom menu
  nav: "#FFFFFF",
  navBorder: "#E9E7F2",
  navActive: "#5D3B91",
  navMuted: "#A2A4AF",
  badge: "#6A43B5",
  badgeForeground: "#FFFFFF",

  // swipe screen
  swipeStage: "#2E1D4A",
  swipeStageForeground: "#FFFFFF",
  swipeChip: "#FFFFFF29",
  cardInfo: "#DAD6E8",
  toastSwipe: "#4A4160E6",
  nopeNeon: "#FF5C7A",
  nopeNeonLight: "#FFC2CD",
  likeNeon: "#2EF08A",
  likeNeonLight: "#B8FFD6",
  qtyNeon: "#B79CFF",
  stampAdd: "#10C765",
  stampNope: "#FF3B62",
  navDark: "#221536",
  navDarkBorder: "#3A2A55",
  navDarkMuted: "#9A90B2",
  navDarkActive: "#C9B2FF",

  categoryForeground: "#FFFFFF",
};

// category id -> color
export const categoryColors: Record<number, string> = {
  1: "#3949AB",
  2: "#D94F4F",
  3: "#B07316",
  4: "#188A42",
  5: "#256AD8",
  6: "#8259C9",
  7: "#177F8F",
  8: "#C25E14",
  9: "#C94485",
  10: "#6B4A35",
  11: "#6B7A1F",
  12: "#3F5468",
  13: "#8E2F7A",
  14: "#0E8A6A",
  15: "#A83A2A",
  16: "#5235A8",
  17: "#0B7AA8",
  18: "#8A6A12",
  19: "#B83A5C",
  20: "#2F6B3A",
  21: "#2B6F8F",
};

export const text = {
  titleLarge: { fontFamily: "DMSans_700Bold", fontSize: 22, lineHeight: 28 },
  headingH2: { fontFamily: "DMSans_700Bold", fontSize: 18, lineHeight: 24 },
  headingH3: { fontFamily: "DMSans_700Bold", fontSize: 16, lineHeight: 22 },
  bodyLarge: { fontFamily: "DMSans_400Regular", fontSize: 16, lineHeight: 22 },
  bodyLargeStrong: { fontFamily: "DMSans_600SemiBold", fontSize: 16, lineHeight: 22 },
  bodyRegular: { fontFamily: "DMSans_400Regular", fontSize: 14, lineHeight: 20 },
  bodyMedium: { fontFamily: "DMSans_500Medium", fontSize: 14, lineHeight: 20 },
  bodyStrong: { fontFamily: "DMSans_600SemiBold", fontSize: 14, lineHeight: 20 },
  buttonLarge: { fontFamily: "DMSans_700Bold", fontSize: 16, lineHeight: 22 },
  buttonSmall: { fontFamily: "DMSans_700Bold", fontSize: 14, lineHeight: 20 },
  captionRegular: { fontFamily: "DMSans_400Regular", fontSize: 12, lineHeight: 16 },
  captionStrong: { fontFamily: "DMSans_600SemiBold", fontSize: 12, lineHeight: 16 },
  overline: { fontFamily: "DMSans_800ExtraBold", fontSize: 12, lineHeight: 16, letterSpacing: 0.72 },
  displayStamp: { fontFamily: "DMSans_800ExtraBold", fontSize: 34, letterSpacing: 2 }, // ADD, NOPE
};

// space[4] is space/4 in Figma: 4 * 4 = 16 pixels
export const space = {
  0.5: 2,
  1: 4,
  1.5: 6,
  2: 8,
  2.5: 10,
  3: 12,
  3.5: 14,
  4: 16,
  5: 20,
  6: 24, // from the side of a screen
  7: 28,
  8: 32,
};

export const radius = {
  md: 8,
  full: 999, // circle
};
