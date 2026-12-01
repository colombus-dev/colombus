import axios from "axios";
import type { KaggleNotebookList, PatternGroup, PpmResult } from "@/lib/types";
import { Pattern } from "@/lib/types";
import { useColombusStore } from "@/store";

export type StepNode = {
	id: string;
	name: string;
	number_children: number;
};
export type MetaInstructionNode = {
	id: string;
	step_id: string;
	algorithm_family: string | null;
	algorithm_name: string | null;
	library: string | null;
	function: string | null;
	number_children: number;
};
export type CodeNode = {
	id: string;
	meta_instruction_id: string;
	content: string;
};
export type GraphDefinition = {
	id: string;
	name: string;
	steps: StepNode[];
	meta_instructions: MetaInstructionNode[];
	codes: CodeNode[];
};

type ProfileNodesResponse = {
	id: string;
	name: string;
	steps: {
		name: string;
		meta_instructions: (Omit<
			MetaInstructionNode,
			"id" | "step_id" | "number_children"
		> & {
			id: number;
			codes: { id: number; content: string }[];
		})[];
	}[];
};
export const ProfileFileExtension = ".json";
export const NotebookFileExtension = ".ipynb";

const API_KEY_HEADER_NAME = "x-jwt-token";

const baseURL = `${import.meta.env.BASE_URL}api`;

const axiosInstance = axios.create({
	baseURL,
});

axiosInstance.interceptors.request.use((config) => {
	const token = useColombusStore.getState().jwtToken;
	if (token) {
		config.headers[API_KEY_HEADER_NAME] = token;
	}
	return config;
});

axiosInstance.interceptors.response.use(
	(r) => r,
	(error) => {
		if (error.response?.status === 401) {
			useColombusStore.getState().setJwtToken(undefined);
		}
		return Promise.reject(error);
	},
);

export type Project = { id: string; name: string };

export function isBadRequest(err: any): boolean {
	return err?.response?.status === 400;
}

export function getApiErrorMessage(err: any, fallback: string): string {
	const detail = err?.response?.data?.detail;
	if (typeof detail === "string" && detail !== "") {
		return detail;
	}
	if (Array.isArray(detail) && typeof detail[0]?.msg === "string") {
		return detail[0].msg;
	}
	if (
		err?.response === undefined &&
		typeof err?.message === "string" &&
		err.message !== ""
	) {
		return err.message;
	}
	return fallback;
}

export async function createNewProject(name: string) {
	return await axiosInstance
		.post<string>("/projects", {
			name,
		})
		.then(({ data }) => data);
}

export async function getAllProjects(signal?: AbortSignal) {
	return await axiosInstance
		.get<Project[]>("/projects", { signal })
		.then(({ data }) => data);
}

export async function renameProject(projectId: string, name: string) {
	return await axiosInstance
		.patch<string>(`/projects/${projectId}`, { name })
		.then(({ data }) => data);
}

export async function deleteProject(projectId: string) {
	await axiosInstance.delete(`/projects/${projectId}`);
}

function toGraphDefinition(profile: ProfileNodesResponse): GraphDefinition {
	const graph: GraphDefinition = {
		id: profile.id,
		name: profile.name,
		steps: [],
		meta_instructions: [],
		codes: [],
	};
	for (const [stepIndex, step] of profile.steps.entries()) {
		const stepId = `step_${stepIndex}`;
		graph.steps.push({
			id: stepId,
			name: step.name,
			number_children: step.meta_instructions.length,
		});
		for (const { id, codes, ...labels } of step.meta_instructions) {
			const metaInstructionId = `meta_instruction_${id}`;
			graph.meta_instructions.push({
				...labels,
				id: metaInstructionId,
				step_id: stepId,
				number_children: codes.length,
			});
			for (const code of codes) {
				graph.codes.push({
					id: `code_${code.id}`,
					meta_instruction_id: metaInstructionId,
					content: code.content,
				});
			}
		}
	}
	return graph;
}

export async function getGraphNodes(projectId: string, profileId: string) {
	return await axiosInstance
		.get<ProfileNodesResponse>(
			`/projects/${projectId}/profiles/${profileId}/nodes`,
		)
		.then(({ data }) => toGraphDefinition(data));
}

export type ProfileSummary = {
	id: string;
	name: string;
	score: number | null;
};

export type ProjectDetails = Project & { profiles: ProfileSummary[] };

export async function getProject(projectId: string) {
	return await axiosInstance
		.get<ProjectDetails>(`/projects/${projectId}`)
		.then(({ data }) => data);
}

export async function postNotebookOrProfiles(projectId: string, files: File[]) {
	const formData = new FormData();
	for (const file of files)
		file.name.endsWith(ProfileFileExtension)
			? formData.append("profile_files", file)
			: file.name.endsWith(NotebookFileExtension)
				? formData.append("notebook_files", file)
				: console.assert("Failed to upload unknown file type {file.name}");
	return await axiosInstance
		.post<string[]>(`/projects/${projectId}/profiles`, formData, {
			headers: {
				accept: "application/json",
				"Content-Type": "multipart/form-data",
			},
		})
		.then(({ data }) => data);
}

let metaInstructionKeys: Promise<string[]> | undefined;

export function getMetaInstructionKeys() {
	metaInstructionKeys ??= axiosInstance
		.get<string[]>("/meta-instruction/keys")
		.then(({ data }) => data)
		.catch((error) => {
			metaInstructionKeys = undefined;
			throw error;
		});
	return metaInstructionKeys;
}

export async function getAllPatterns(projectId: string) {
	return await axiosInstance
		.get<Pattern[]>(`/projects/${projectId}/patterns`)
		.then(({ data }) => Pattern.array().parse(data));
}

export async function parsePpm(projectId: string, content: string) {
	return await axiosInstance
		.post<Pattern>(`/projects/${projectId}/patterns/parse`, {
			pattern_dsl: content,
		})
		.then(({ data }) => data);
}

export async function postApplyPpmFilter(
	projectId: string,
	pattern: PatternGroup[],
) {
	return await axiosInstance
		.post<PpmResult[]>(`/projects/${projectId}/patterns/execute`, pattern)
		.then(({ data }) => data);
}

export async function postApplySavedPpmFilter(
	projectId: string,
	patternId: string,
) {
	return await axiosInstance
		.post<PpmResult[]>(`/projects/${projectId}/patterns/${patternId}/execute`)
		.then(({ data }) => data);
}

export async function searchKaggleCompetitions(
	projectId: string,
	search: string,
) {
	return await axiosInstance
		.get<{ ref: string; title: string; description: string }[]>(
			`/projects/${projectId}/kaggle/competitions`,
			{ params: { search } },
		)
		.then(({ data }) => data);
}

export async function getKaggleStatus() {
	return await axiosInstance
		.get<{ available: boolean }>("/kaggle/status")
		.then(({ data }) => data.available);
}

export async function getKaggleCompetitionNotebooks(
	projectId: string,
	competition: string,
	pageToken?: string,
) {
	return await axiosInstance
		.get<KaggleNotebookList>(`/projects/${projectId}/kaggle/notebooks`, {
			params: { competition, page_token: pageToken },
		})
		.then(({ data }) => data);
}

export async function postImportKaggle(
	projectId: string,
	payload: {
		competition?: string;
		slugs?: string[];
		scores?: Record<string, number>;
	},
) {
	return await axiosInstance
		.post<string[]>(`/projects/${projectId}/profiles/kaggle`, payload)
		.then(({ data }) => data);
}

export async function postSavePpm(projectId: string, pattern: Pattern) {
	return await axiosInstance
		.post<string>(`/projects/${projectId}/patterns`, pattern)
		.then(({ data }) => data);
}

export async function deletePpm(projectId: string, patternId: string) {
	return await axiosInstance.delete(
		`/projects/${projectId}/patterns/${patternId}`,
	);
}

export async function postFrequentPatternsMatrixPlotly(
	projectId: string,
	profileIds?: string[],
) {
	return await axiosInstance
		.post<any>(`/projects/${projectId}/stats/patterns`, {
			profile_ids: profileIds,
		})
		.then(({ data }) => data);
}

export async function postFrequentStepsData(
	projectId: string,
	profileIds?: string[],
) {
	return await axiosInstance
		.post<[string, number][]>(`/projects/${projectId}/stats/steps/frequency`, {
			profile_ids: profileIds,
		})
		.then(({ data }) => data.map((d) => ({ step: d[0], frequency: d[1] })));
}

export async function getAuthConfig(): Promise<{
	auth_required: boolean;
	google_client_id: string;
}> {
	return await axiosInstance
		.get<{ auth_required: boolean; google_client_id: string }>("/auth/config")
		.then(({ data }) => data);
}

export async function authGoogle(credential: string) {
	return await axiosInstance
		.post<{ jwt_token: string; exp: number }>("/auth/google", { credential })
		.then(({ data }) => data);
}
