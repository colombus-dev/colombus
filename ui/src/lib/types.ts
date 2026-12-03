import type * as monaco_editor from "monaco-editor";
import { z } from "zod";

export const PatternGroupMetaInstruction = z.record(
	z.string(),
	z
		.string()
		.nullable()
		.transform((x) => x ?? undefined),
);

// we need to explicitly define the type (instead of zod.infer) because of
// nullable which is causing type errors in PatternGroup
export type PatternGroupMetaInstruction = Record<
	string,
	string | null | undefined
>;

const basePatternGroup = z.object({
	name: z.string(),
	steps: z.string().array().default([]),
	metaInstructions: PatternGroupMetaInstruction.array()
		.nullable()
		.transform((x) => x ?? undefined)
		.optional(),
	multiplicity: z.enum(["*", "+", "1"]).default("1"),
	metaCharacters: z.object({
		startsWith: z.boolean().default(false),
		endsWith: z.boolean().default(false),
		negate: z.boolean().default(false),
	}),
});

const basePattern = z.object({
	id: z.string().optional(),
	name: z.string().optional(),
	dsl_content: z.string().optional(),
});

export type PatternGroup = {
	name: string;
	steps?: string[];
	metaInstructions?: PatternGroupMetaInstruction[] | null;
	multiplicity?: "*" | "+" | "1";
	metaCharacters?: {
		startsWith?: boolean;
		endsWith?: boolean;
		negate?: boolean;
	};
	subpattern?: Pattern | null;
};

export type Pattern = {
	id?: string;
	name?: string;
	groups?: PatternGroup[];
	dsl_content?: string;
};

export const Pattern: z.ZodType<Pattern> = basePattern
	.extend({
		groups: z.lazy(() => PatternGroup.array().optional()),
	})
	.strict();

export const PatternGroup: z.ZodType<PatternGroup> = basePatternGroup
	.extend({
		subpattern: z.lazy(() =>
			Pattern.nullable()
				.transform((x) => x ?? undefined)
				.optional(),
		),
	})
	.strict();

export const PpmResult = z.object({
	profile_id: z.string(),
	profile_name: z.string(),
	occurrences: z.number(),
});

export type PpmResult = z.infer<typeof PpmResult>;

// Monaco editor (for DSL)
export type MonacoEditor = typeof monaco_editor;

export type Features = {
	flink_enabled: boolean;
	kaggle_enabled: boolean;
	ml_profiler_enabled: boolean;
	stats_enabled: boolean;
};

export type AppConfig = {
	auth_required: boolean;
	google_client_id: string;
	features: Features;
};

export type KaggleNotebookList = {
	notebooks: {
		ref: string;
		title: string;
		author: string;
		score?: number | null;
	}[];
	next_page_token: string | null;
};
