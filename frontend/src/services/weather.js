// 
// CropSense  Weather Service
// Wraps all weather-related API calls
// 

import api from "./api.js";

//  Get Current Weather 
export const getCurrentWeather = async (location) => {
  const response = await api.get("/api/weather/current", {
    params: { location },
  });
  return response.data;
};

//  Get 7-Day Forecast 
export const getForecast = async (location) => {
  const response = await api.get("/api/weather/forecast", {
    params: { location },
  });
  return response.data;
};

//  Get Location Coordinates 
export const getCoordinates = async (location) => {
  const response = await api.get("/api/weather/coordinates", {
    params: { location },
  });
  return response.data;
};

//  Get Weather-Based Farming Alerts 
export const getWeatherAlerts = async (location) => {
  const response = await api.get("/api/weather/alerts", {
    params: { location },
  });
  return response.data;
};

//  Get Complete Weather Summary 
// Combines current + forecast + alerts in a single call
export const getWeatherSummary = async (location) => {
  const response = await api.get("/api/weather/summary", {
    params: { location },
  });
  return response.data;
};