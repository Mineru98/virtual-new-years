import { DataArrayTexture, LinearFilter, LinearMipmapLinearFilter, RepeatWrapping, RGBAFormat, UnsignedByteType } from 'three';

/** surfaces.webp에 위에서부터 쌓인 표면의 순서 */
export const surface = { sand: 0, grass: 1, rock: 2, snow: 3, asphalt: 4, wood: 5, stone: 6, plaster: 7, shingle: 8, fabric: 9, metal: 10, concrete: 11, bark: 12 } as const;

export const SURFACE_COUNT = 13;

/** 세로로 쌓은 그림 한 장을 텍스처 배열로 바꾼다. R, G는 노멀, B는 밝기이다. */
export async function loadSurfaces(url: string, size: number, anisotropy: number): Promise<DataArrayTexture> {
  const image = new Image();
  image.src = url;
  await image.decode();
  const canvas = document.createElement('canvas');
  canvas.width = size;
  canvas.height = size * SURFACE_COUNT;
  const context = canvas.getContext('2d', { willReadFrequently: true });
  if (!context) throw new Error('표면 그림을 읽지 못했습니다');
  context.drawImage(image, 0, 0, canvas.width, canvas.height);
  const { data } = context.getImageData(0, 0, canvas.width, canvas.height);
  const texture = new DataArrayTexture(new Uint8Array(data.buffer), size, size, SURFACE_COUNT);
  texture.format = RGBAFormat;
  texture.type = UnsignedByteType;
  texture.wrapS = texture.wrapT = RepeatWrapping;
  texture.magFilter = LinearFilter;
  texture.minFilter = LinearMipmapLinearFilter;
  texture.generateMipmaps = true;
  texture.anisotropy = anisotropy;
  texture.needsUpdate = true;
  canvas.width = canvas.height = 0;
  return texture;
}
