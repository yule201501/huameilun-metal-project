// Shared by the home photo module (HomeProcessing) and the dark icon band on the products page (ProcessingBand).
export type ProcessingCode = 'machinery' | 'components' | 'electric-machines' | 'apparatus' | 'telecom' | 'food-medical' | 'electronic-enclosures' | 'bent-enclosures'
// Line icons on a 64x64 grid, drawn for this site: white stroke on the accent diamond.
export const processingIcons: Record<ProcessingCode, string> = {
  machinery: '<rect x="10" y="51" width="26" height="7" rx="2"/><path d="M23 51v-4"/><circle cx="23" cy="42.5" r="4.5"/><path d="M26 39.5 36 28.3"/><circle cx="39" cy="25" r="4.5"/><path d="M42.5 27.9 49 33"/><circle cx="51" cy="35" r="3.2"/><path d="M48.5 37.8 45.5 46M53.5 37.8 55.5 46"/><rect x="45" y="49" width="12" height="5" rx="1"/><path d="M41 60h20"/>',
  components: '<path d="M31.5 28.5 36.2 26.3 38.8 29.2 36.1 33.6 41.1 34.5 41.5 38.4 36.8 40.3 40.3 44.1 38.3 47.4 33.3 46.2 34 51.3 30.4 52.9 27.1 48.9 24.7 53.4 20.9 52.6 20.5 47.5 15.8 49.7 13.2 46.8 15.9 42.4 10.9 41.5 10.5 37.6 15.2 35.7 11.7 31.9 13.7 28.6 18.7 29.8 18 24.7 21.6 23.1 24.9 27.1 27.3 22.6 31.1 23.4Z"/><circle cx="26" cy="38" r="4"/><path d="M51.5 21.4 54.6 23.9 53.2 26.7 49.3 25.8 49.7 29.8 46.8 30.8 44.6 27.5 42.1 30.6 39.3 29.2 40.2 25.3 36.2 25.7 35.2 22.8 38.5 20.6 35.4 18.1 36.8 15.3 40.7 16.2 40.3 12.2 43.2 11.2 45.4 14.5 47.9 11.4 50.7 12.8 49.8 16.7 53.8 16.3 54.8 19.2Z"/><circle cx="45" cy="21" r="2.4"/>',
  'electric-machines': '<rect x="16" y="25" width="28" height="22" rx="4"/><path d="M24 25v22M31 25v22M38 25v22"/><path d="M16 36H8M8 32v8"/><rect x="23" y="15" width="14" height="10" rx="2"/><circle cx="52" cy="36" r="8.5"/><path d="M53.5 31.5l-4 5.5h4l-2.5 4.5"/>',
  apparatus: '<rect x="11" y="12" width="42" height="40" rx="5"/><rect x="18" y="19" width="28" height="15" rx="2"/><path d="M22 26.5h5l3-4.5 4 7 3-2.5h5"/><circle cx="23" cy="44" r="3.2"/><circle cx="35" cy="44" r="3.2"/><rect x="41" y="41" width="6" height="6" rx="1"/>',
  telecom: '<rect x="10" y="10" width="30" height="44" rx="3"/><path d="M10 26h30M10 40h30"/><path d="M16 18h8M16 33h6M16 47h8"/><circle cx="33" cy="18" r="1.3"/><circle cx="33" cy="33" r="1.3"/><circle cx="33" cy="47" r="1.3"/><path d="M46 14a10 10 0 0 1 10 10M46 8a16 16 0 0 1 16 16"/>',
  'food-medical': '<path d="M6 48h52"/><path d="M13 48a19 19 0 0 1 38 0"/><path d="M29 29a3 3 0 0 1 6 0"/><circle cx="50" cy="17" r="8.5"/><path d="M50 13v8M46 17h8"/>',
  'electronic-enclosures': '<rect x="5" y="12" width="35" height="40" rx="4"/><path d="M26 22l-7 11h6l-3 10"/><path d="M40 32h6"/><rect x="46" y="24" width="12" height="16" rx="3"/><path d="M58 28h3M58 36h3"/>',
  'bent-enclosures': '<path d="M10 10v30a14 14 0 0 0 14 14h16a14 14 0 0 0 14-14V10"/><path d="M18 10v30a6 6 0 0 0 6 6h16a6 6 0 0 0 6-6V10"/><path d="M10 10h8M46 10h8"/>'
}
// code, simplified Chinese name, English name; the other locales come from the translation dictionary.
export const processingLabels: [ProcessingCode, string, string][] = [
  ['machinery', '机械类钣金', 'Machinery sheet metal'],
  ['components', '零配件钣金', 'Component sheet metal'],
  ['electric-machines', '电机类钣金', 'Electric machine sheet metal'],
  ['apparatus', '器械类钣金', 'Apparatus sheet metal'],
  ['telecom', '电信设备类钣金', 'Telecom equipment sheet metal'],
  ['food-medical', '食品医疗类钣金', 'Food & medical sheet metal'],
  ['electronic-enclosures', '电子外壳钣金/不断电设备', 'Electronic enclosures / UPS equipment'],
  ['bent-enclosures', '各式金属曲折外壳', 'Bent metal enclosures']
]
