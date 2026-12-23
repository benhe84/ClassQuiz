<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { goto } from '$app/navigation';
	import { navbarVisible } from '$lib/stores.svelte.ts';
	import { getLocalization } from '$lib/i18n';
	import { answer_style } from '$lib/answer_style';
	import AnswerShape from '$lib/components/AnswerShape.svelte';
	import WebPOpenGraph from '$lib/assets/landing/opengraph-home.webp';
	import JpgOpenGraph from '$lib/assets/landing/opengraph-home.jpg';

	const { t } = getLocalization();
	navbarVisible.visible = true;

	let pin = $state('');
	const join = (e: Event) => {
		e.preventDefault();
		if (pin.length === 6) goto(`/play?pin=${pin}`);
	};

	const demo_answers = ['for', 'while', 'do-while', 'foreach'];

	const steps = [
		{
			title: $t('design.step1'),
			text: $t('design.step1_text')
		},
		{
			title: $t('design.step2'),
			text: $t('design.step2_text')
		},
		{
			title: $t('design.step3'),
			text: $t('design.step3_text')
		}
	];

	const reasons = [
		'no_player_limit',
		'no_tracking',
		'self_hostable',
		'completely_free',
		'quiz_results_downloadable',
		'download_quizzes',
		'multilingual',
		'community_driven'
	];
</script>

<svelte:head>
	<title>ClassQuiz - {$t('index_page.meta.title')}</title>
	<meta name="description" content={$t('index_page.meta.description')} />
	<meta property="og:url" content="https://classquiz.de/" />
	<meta property="og:type" content="website" />
	<meta property="og:title" content="ClassQuiz - {$t('index_page.meta.title')}" />
	<meta
		property="og:description"
		content="ClassQuiz is a quiz-application like KAHOOT!, but open-source."
	/>
	<meta property="og:image" content={JpgOpenGraph} />
	<meta name="twitter:card" content="summary_large_image" />
	<meta property="twitter:domain" content="classquiz.de" />
	<meta property="twitter:url" content="https://classquiz.de/" />
	<meta name="twitter:title" content="ClassQuiz - {$t('index_page.meta.title')}" />
	<meta
		name="twitter:description"
		content="ClassQuiz is a quiz-application like KAHOOT!, but open-source."
	/>
	<meta name="twitter:image" content={WebPOpenGraph} />
</svelte:head>

<section class="mx-auto grid w-full max-w-[76rem] items-center gap-14 px-4 pt-10 pb-20 sm:px-8 lg:grid-cols-2 lg:pt-16">
	<div class="flex min-w-0 flex-col gap-6">
		<h1 class="text-[clamp(2.5rem,5vw,3.9rem)] leading-[1.03] font-extrabold tracking-[-0.03em]">
			{$t('design.hero_1')}<br />{$t('design.hero_2')}
		</h1>
		<p class="text-secondary max-w-md text-lg">
			{$t('design.hero_text')}
		</p>

		<form onsubmit={join} class="card flex max-w-md flex-col p-5">
			<label for="pin" class="label">{$t('design.have_pin')}</label>
			<div class="flex flex-wrap gap-2.5">
				<input
					id="pin"
					bind:value={pin}
					oninput={() => (pin = pin.replace(/\D/g, ''))}
					inputmode="numeric"
					autocomplete="off"
					maxlength="6"
					placeholder={$t('design.six_digits')}
					class="input h-13 w-0 min-w-40 flex-1 text-xl font-bold tracking-widest"
				/>
				<button type="submit" disabled={pin.length !== 6} class="btn btn-primary btn-lg">
					{$t('design.join')}
				</button>
			</div>
		</form>

		<p class="text-secondary">
			{$t('design.teaching')} <a href="/account/login?returnTo=/create" class="link">{$t('design.first_quiz')}</a>
		</p>
	</div>

	<div class="relative pb-16" aria-hidden="true">
		<div class="stage dark flex flex-col gap-5 rounded-3xl p-6 pb-32 sm:p-7 sm:pb-32">
			<div class="text-secondary flex justify-between font-semibold">
				<span>{$t('design.question_of', { n: 3, total: 8 })}</span><span>12 {$t('design.seconds')}</span>
			</div>
			<p class="font-display text-2xl leading-tight font-bold sm:text-3xl">
				{$t('design.demo_question')}
			</p>
			<div class="grid grid-cols-2 gap-3">
				{#each demo_answers as answer, i}
					<div class="answer-tile" style={answer_style(null, i)}>
						<AnswerShape index={i} />{answer}
					</div>
				{/each}
			</div>
		</div>
		<div
			class="outline-bg absolute right-8 bottom-0 grid h-44 w-40 grid-cols-2 gap-2 rounded-[1.6rem] border-[7px] border-[#14183a] bg-white p-2.5"
		>
			{#each demo_answers as _, i}
				<div class="grid place-items-center rounded-lg" style={answer_style(null, i)}>
					<AnswerShape index={i} />
				</div>
			{/each}
		</div>
	</div>
</section>

<section class="bg-surface border-base border-y">
	<div class="mx-auto flex max-w-[76rem] flex-col gap-8 px-4 py-16 sm:px-8">
		<h2 class="text-3xl font-bold sm:text-4xl">{$t('index_page.how_does_classquiz_work')}</h2>
		<ol class="grid gap-9 md:grid-cols-3">
			{#each steps as step, i}
				<li class="flex flex-col gap-2">
					<span style="color: var(--answer-{['a', 'b', 'c'][i]})"
						><AnswerShape index={i} class="h-10 w-10" /></span
					>
					<h3 class="mt-2 text-xl font-bold">{step.title}</h3>
					<p class="text-secondary">{step.text}</p>
				</li>
			{/each}
		</ol>
	</div>
</section>

<section class="mx-auto flex w-full max-w-[76rem] flex-col gap-8 px-4 py-16 sm:px-8">
	<h2 class="text-3xl font-bold sm:text-4xl">{$t('index_page.why_classquiz')}</h2>
	<dl class="grid gap-x-12 gap-y-7 md:grid-cols-2">
		{#each reasons as reason}
			<div>
				<dt class="text-lg font-bold">{$t(`index_page.${reason}`)}</dt>
				<dd class="text-secondary mt-1">{$t(`index_page.${reason}_content`)}</dd>
			</div>
		{/each}
	</dl>
	<div class="flex flex-wrap gap-3 pt-2">
		<a href="/account/login" class="btn btn-primary btn-lg">{$t('design.start_free')}</a>
		<a href="/explore" class="btn btn-secondary btn-lg">{$t('design.explore')}</a>
	</div>
</section>

<style>
	.outline-bg {
		outline: 4px solid var(--bg);
	}
</style>
