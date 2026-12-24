// SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
//
// SPDX-License-Identifier: MPL-2.0

export enum ElementTypes {
	Text = 'TEXT', // eslint-disable-line no-unused-vars
	Headline = 'HEADLINE', // eslint-disable-line no-unused-vars
	Image = 'IMAGE', // eslint-disable-line no-unused-vars
	Rectangle = 'RECTANGLE', // eslint-disable-line no-unused-vars
	Circle = 'CIRCLE' // eslint-disable-line no-unused-vars
}

export interface QuizData {
	title: string;
	description: string;
	quiz_id: string;
	questions: Question[];
	game_id: string;
	game_pin: string;
	started: boolean;
	cover_image?: string;
	background_color?: string;
	background_image?: string;
	category?: string | null;
	teams?: number;
	likes: number;
	dislikes: number;
	plays: number;
	views: number;
}

export enum QuizQuestionType {
	ABCD = 'ABCD', // eslint-disable-line no-unused-vars
	RANGE = 'RANGE', // eslint-disable-line no-unused-vars
	VOTING = 'VOTING', // eslint-disable-line no-unused-vars
	SLIDE = 'SLIDE', // eslint-disable-line no-unused-vars
	TEXT = 'TEXT', // eslint-disable-line no-unused-vars
	ORDER = 'ORDER', // eslint-disable-line no-unused-vars
	CHECK = 'CHECK', // eslint-disable-line no-unused-vars
	MATCH = 'MATCH', // eslint-disable-line no-unused-vars
	GAP = 'GAP' // eslint-disable-line no-unused-vars
}

export interface RangeQuizAnswer {
	min: number;
	max: number;
	min_correct: number;
	max_correct: number;
}

export interface TextQuizAnswer {
	answer: string;
	case_sensitive: boolean;
}

/** Ein Paar, zum Beispiel Begriff und Erklärung */
export interface MatchQuizAnswer {
	answer: string;
	match: string;
}

export interface GapQuizAnswer {
	/** Text mit Lücken: [[Lösung]] oder [[Lösung|andere Lösung]] */
	text: string;
	/** Wörter zur Auswahl statt Eintippen */
	word_bank: boolean;
	wrong_words: string[];
	case_sensitive: boolean;
	is_code: boolean;
}

export interface OrderQuizAnswer {
	answer: string;
	color?: string;
	id?: number;
}

export interface Question {
	time: string;
	question: string;
	type?: QuizQuestionType;
	image?: string;
	answers: Answers;
	hide_results?: boolean;
	/** Mehrzeiliger Programmcode unter der Frage */
	code?: string | null;
}

export type Answers =
	| Answer[]
	| RangeQuizAnswer
	| VotingAnswer[]
	| string
	| TextQuizAnswer[]
	| OrderQuizAnswer[]
	| MatchQuizAnswer[]
	| GapQuizAnswer;

export interface Answer {
	right: boolean;
	answer: string;
	color?: string;
}

export interface VotingAnswer {
	answer: string;
	image?: string;
	color?: string;
}

export interface EditorData {
	public: boolean;
	title: string;
	description: string;
	questions: Question[];
	cover_image?: string;
	background_color?: string;
	background_image?: string;
	category?: string | null;
	/** Zeitpunkt der letzten Änderung, um gleichzeitiges Bearbeiten zu erkennen */
	updated_at?: string;
	/** Das Quiz gehört einem anderen Konto, die Sichtbarkeit lässt sich nicht ändern */
	shared_with_me?: boolean;
}

export interface FileSource {
	media: 'photo' | 'illustration' | 'graphic';
	title: string;
	title_url: string;
	author: string;
	author_url: string;
	license: string;
	license_url: string;
}

export interface QuizSource {
	place: 'cover' | 'background' | 'question';
	question: number | null;
	source: FileSource;
}

export interface PrivateImageData {
	id: string;
	uploaded_at: string;
	mime_type: string;
	hash?: string;
	size?: number;
	deleted_at?: string;
	alt_text?: string;
	filename?: string;
	thumbhash?: string;
	server?: string;
	imported: boolean;
	quizzes: { id: string }[];
	quiztivities: { id: string }[];
}
