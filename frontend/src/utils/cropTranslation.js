// 
// CropSense  Crop Name Translation Helper
// Maps backend crop keys (English, lowercase) to display names
// in the farmer's currently selected language
// 

import cropNames from "../locales/crop_names.json";

/**
 * Get the localized display name for a crop.
 *
 * @param {string} cropKey   crop name as returned by backend (e.g. "rice", "Rice")
 * @param {string} language  current language code ("en" | "hi" | "mr")
 * @returns {string}  translated crop name, or original if not found
 */
export function getCropDisplayName(cropKey, language = "en") {
  if (!cropKey) return "";

  const normalizedKey = cropKey.toLowerCase().trim();
  const entry = cropNames[normalizedKey];

  if (!entry) {
    // Unknown crop  fall back to original casing instead of breaking UI
    console.warn(` No translation found for crop: "${cropKey}"`);
    return cropKey;
  }

  return entry[language] || entry.en;
}

/**
 * Translate an entire array of crop prediction objects in place
 * (used on CropResult.jsx where backend returns top 5 crops).
 *
 * @param {Array} crops     array of { crop, confidence, season, ... }
 * @param {string} language
 * @returns {Array}  same array with `crop` field localized
 */
export function translateCropList(crops = [], language = "en") {
  return crops.map((item) => ({
    ...item,
    crop: getCropDisplayName(item.crop, language),
  }));
}