// SPDX-FileCopyrightText: 2026 benhe84
//
// SPDX-License-Identifier: MPL-2.0

export interface TeamScore {
	team: number;
	size: number;
	/** Durchschnitt je Person, damit unterschiedlich große Teams gleiche Chancen haben */
	score: number;
}

export const sort_teams = (scores: TeamScore[]): TeamScore[] =>
	scores.filter((s) => s.size > 0).sort((a, b) => b.score - a.score || a.team - b.team);

/** Teamwertung eines gespeicherten Ergebnisses */
export const get_team_scores = (
	teams: Record<string, number>,
	points: Record<string, string | number>
): TeamScore[] => {
	const sums = new Map<number, { size: number; total: number }>();
	for (const [name, team] of Object.entries(teams)) {
		const entry = sums.get(team) ?? { size: 0, total: 0 };
		entry.size += 1;
		entry.total += Number(points[name]) || 0;
		sums.set(team, entry);
	}
	return sort_teams(
		[...sums].map(([team, { size, total }]) => ({ team, size, score: Math.round(total / size) }))
	);
};
