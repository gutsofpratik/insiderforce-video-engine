/** Abstract test artwork used only by the preset galleries. */
export const galleryArtwork = (variant = 0): string => {
  const [background, accent, highlight] = [
    ['#171e3a', '#7688ff', '#cbd4ff'],
    ['#233934', '#58b895', '#c8f0dc'],
    ['#352432', '#ce7996', '#f4cade'],
  ][variant % 3];
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">
    <rect width="1920" height="1080" fill="${background}"/>
    <path d="M0 765L740 0h385L89 1080H0Z" fill="${accent}" opacity=".4"/>
    <circle cx="1270" cy="475" r="360" fill="${accent}"/>
    <rect x="340" y="450" width="940" height="415" rx="96" fill="${highlight}" opacity=".86"/>
    <path d="M1550 398v355M1373 575h355" stroke="${highlight}" stroke-width="18" stroke-linecap="round"/>
  </svg>`;
  return `data:image/svg+xml,${encodeURIComponent(svg)}`;
};
