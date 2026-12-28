import type { Texture, WebGLRenderer } from 'three';
import { GLTFLoader, type GLTF } from 'three/addons/loaders/GLTFLoader.js';
import { KTX2Loader } from 'three/addons/loaders/KTX2Loader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';

const base = import.meta.env.BASE_URL;

export class Assets {
  private readonly gltf: GLTFLoader;
  private readonly ktx2: KTX2Loader;
  private readonly loaded = new Map<string, number>();
  private manifest: Record<string, number> = {};
  private sizes: Record<string, number> = {};

  /** 0에서 1 사이의 전체 진행률을 전달받는다. */
  onProgress: (ratio: number) => void = () => {};

  constructor(renderer: WebGLRenderer) {
    this.ktx2 = new KTX2Loader().detectSupport(renderer);
    this.gltf = new GLTFLoader().setKTX2Loader(this.ktx2).setMeshoptDecoder(MeshoptDecoder);
  }

  async texture(file: string): Promise<Texture> {
    const texture = await this.ktx2.loadAsync(`${base}models/${file}`, (event) => this.report(file, event.loaded));
    this.report(file, this.manifest[file]);
    return texture;
  }

  /** first에 적은 파일만 진행률에 넣는다. */
  async init(first: string[]): Promise<void> {
    this.sizes = await this.fetchJson<Record<string, number>>('manifest.json');
    this.manifest = Object.fromEntries(first.map((file) => [file, this.sizes[file] ?? 0]));
  }

  has(file: string): boolean {
    return file in this.sizes;
  }

  url(file: string): string {
    return `${base}models/${file}`;
  }

  /** 직접 불러온 파일이 끝났다고 알린다. */
  done(file: string): void {
    this.report(file, this.manifest[file]);
  }

  async model(file: string): Promise<GLTF> {
    const gltf = await this.gltf.loadAsync(`${base}models/${file}`, (event) => this.report(file, event.loaded));
    this.report(file, this.manifest[file]);
    return gltf;
  }

  async json<T>(file: string): Promise<T> {
    const data = await this.fetchJson<T>(file);
    this.report(file, this.manifest[file]);
    return data;
  }

  private async fetchJson<T>(file: string): Promise<T> {
    const response = await fetch(`${base}models/${file}`);
    if (!response.ok) throw new Error(`${file}을(를) 불러오지 못했습니다 (${response.status})`);
    return (await response.json()) as T;
  }

  private report(file: string, bytes: number): void {
    if (!(file in this.manifest)) return;
    this.loaded.set(file, Math.min(bytes, this.manifest[file] ?? bytes));
    const total = Object.values(this.manifest).reduce((sum, size) => sum + size, 0);
    const done = [...this.loaded.values()].reduce((sum, size) => sum + size, 0);
    this.onProgress(total > 0 ? Math.min(1, done / total) : 1);
  }
}
