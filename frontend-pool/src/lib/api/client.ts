/**
 * API client for Synthesis Pool backend
 * Base URL: http://localhost:8000
 */

const BASE_URL = 'http://localhost:8000/api';

export class ApiError extends Error {
	constructor(
		public status: number,
		message: string
	) {
		super(message);
		this.name = 'ApiError';
	}
}

async function request<T>(endpoint: string, options: RequestInit = {}): Promise<T> {
	const url = `${BASE_URL}${endpoint}`;

	const config: RequestInit = {
		headers: {
			'Content-Type': 'application/json',
			...options.headers
		},
		...options
	};

	const response = await fetch(url, config);

	if (!response.ok) {
		let message = `HTTP ${response.status}`;
		try {
			const data = await response.json();
			message = data.detail || data.message || message;
		} catch {
			// ignore parse errors
		}
		throw new ApiError(response.status, message);
	}

	return response.json();
}

export async function get<T>(endpoint: string): Promise<T> {
	return request<T>(endpoint, { method: 'GET' });
}

export async function post<T>(endpoint: string, body: unknown): Promise<T> {
	return request<T>(endpoint, {
		method: 'POST',
		body: JSON.stringify(body)
	});
}

export const api = { get, post };
