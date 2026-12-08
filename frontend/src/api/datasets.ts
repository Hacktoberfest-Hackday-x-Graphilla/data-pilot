import { request } from './client';
import type { DatasetSummary, ProfileReport } from './types';

export async function uploadDataset(file: File): Promise<DatasetSummary> {
  const formData = new FormData();
  formData.append('file', file, file.name);

  return request<DatasetSummary>('/api/v1/datasets/upload', {
    method: 'POST',
    body: formData,
  });
}

export async function getDatasetSummary(datasetId: string): Promise<DatasetSummary> {
  return request<DatasetSummary>(`/api/v1/datasets/${encodeURIComponent(datasetId)}`, {
    method: 'GET',
  });
}

export async function profileDataset(datasetId: string): Promise<ProfileReport> {
  return request<ProfileReport>(`/api/v1/datasets/${encodeURIComponent(datasetId)}/profile`, {
    method: 'POST',
  });
}
