<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import type { PageData } from './$types';
	import QuizCover from '$lib/components/QuizCover.svelte';
	import BrownButton from '$lib/components/buttons/brown.svelte';

	interface Props {
		data: PageData;
	}

	let { data }: Props = $props();
</script>

<div class="page flex flex-col gap-7">
	<h1 class="page-title">Moderation</h1>
	<ul class="card divide-line divide-y overflow-hidden p-0">
		{#each data.quizzes as quiz}
			<li class="flex flex-wrap items-center gap-4 p-4">
				<QuizCover
					id={quiz.id}
					cover_image={quiz.cover_image}
					class="h-16 w-24 shrink-0 rounded-xl"
				/>
				<div class="min-w-0 flex-1 basis-60">
					<p class="text-lg font-bold">{@html quiz.title}</p>
					<p class="text-secondary line-clamp-2">{@html quiz.description ?? ''}</p>
				</div>
				<span class="chip">Questions: {quiz.questions.length}</span>
				<a class="btn btn-soft" href="/view/{quiz.id}?mod=true&autoExpand=true&autoReturn=true"
					>View</a
				>
			</li>
		{/each}
	</ul>
	<div class="mx-auto grid grid-cols-3 items-center gap-4 text-center">
		<BrownButton disabled={data.page === '1'} href="/moderation?page={parseInt(data.page) - 1}"
			>Previous Page</BrownButton
		>
		<p>Page {data.page}</p>
		<BrownButton
			disabled={data.quizzes.length !== 20}
			href="/moderation?page={parseInt(data.page) + 1}">Next Page</BrownButton
		>
	</div>
</div>
