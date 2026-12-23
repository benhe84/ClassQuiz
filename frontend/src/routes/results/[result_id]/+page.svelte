<script lang="ts">
	import type { PageData } from './$types';
	import PlayerOverview from './player_overview.svelte';
	import QuestionOverview from './question_overview.svelte';
	import GeneralOverview from './general_overview.svelte';
	import { getLocalization } from '$lib/i18n';

	const { t } = getLocalization();

	interface Props {
		data: PageData;
	}

	let { data }: Props = $props();
</script>

<svelte:head>
	<title>ClassQuiz - {$t('words.results')}</title>
</svelte:head>

{#if data.results === undefined}
	<div class="page page-narrow empty my-auto">
		<h1 class="page-title">{$t('design.no_result')}</h1>
		<a href="/results" class="btn btn-primary">{$t('words.results')}</a>
	</div>
{:else}
	<div class="page flex flex-col gap-12">
		<header>
			<a href="/results" class="link">{$t('words.results')}</a>
			<h1 class="page-title mt-2">{@html data.results.title}</h1>
			<p class="text-secondary mt-1">
				{new Date(data.results.timestamp).toLocaleString([], {
					dateStyle: 'long',
					timeStyle: 'short'
				})}
			</p>
		</header>

		<GeneralOverview
			scores={data.results.player_scores}
			questions={data.results.questions}
			answers={data.results.answers}
		/>

		<section class="flex flex-col gap-4">
			<h2 class="section-title">{$t('words.player', { count: 2 })}</h2>
			<PlayerOverview
				custom_field={data.results.custom_field_data ?? {}}
				scores={data.results.player_scores}
				answers={data.results.answers}
			/>
		</section>

		<section class="flex flex-col gap-4">
			<h2 class="section-title">{$t('words.question', { count: 2 })}</h2>
			<QuestionOverview questions={data.results.questions} answers={data.results.answers} />
		</section>
	</div>
{/if}
