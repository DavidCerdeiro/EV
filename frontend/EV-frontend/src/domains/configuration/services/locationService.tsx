const NOMINATIM_BASE_URL = 'https://nominatim.openstreetmap.org';

export async function validateCity(query: string): Promise<string | null> {
  const response = await fetch(
    `${NOMINATIM_BASE_URL}/search?q=${encodeURIComponent(query)}&format=json&limit=1&accept-language=es`
  );
  if (!response.ok) throw new Error('Error al consultar Nominatim');

  const data = await response.json();
  return data.length > 0 ? data[0].name : null;
}

export async function getCityFromCoords(lat: number, lon: number): Promise<string | null> {
  const response = await fetch(
    `${NOMINATIM_BASE_URL}/reverse?format=json&lat=${lat}&lon=${lon}&accept-language=es`
  );
  if (!response.ok) throw new Error('Error en reverse geocoding');

  const data = await response.json();
  const { address } = data;
  return address?.city || address?.town || address?.village || address?.county || null;
}