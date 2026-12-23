<script lang="ts">
	import { getLocalization } from '$lib/i18n';
	import { navbarVisible } from '$lib/stores.svelte.ts';
	import Spinner from '$lib/Spinner.svelte';
	import { onMount } from 'svelte';
	import { page } from '$app/state';

	navbarVisible.visible = true;

	const { t } = getLocalization();

	let url_input = $state('');
	let file_input: File[] = $state();
	let is_loading = $state(false);

	const kahoot_regex = /^https:\/\/create\.kahoot\.it\/details\/.*\/?([a-zA-Z-\d]{36})\/?$/;

	let url_valid = $derived(kahoot_regex.test(url_input));

	const submit = async (e: Event) => {
		e.preventDefault();
		if (!url_valid) return;

		is_loading = true;

		const match = kahoot_regex.exec(url_input);
		const id = match?.[1];

		const res = await fetch(`/api/v1/quiz/import/${id}`, {
			method: 'POST',
			headers: { 'Content-Type': 'application/json' }
		});

		if (res.status === 200) {
			const skipped = parseInt(res.headers.get('X-Skipped-Questions') ?? '0');
			if (skipped > 0) alert($t('design.kahoot_skipped', { n: skipped }));
			window.location.href = '/dashboard';
		} else if (res.status === 404) {
			alert($t('design.kahoot_missing'));
		} else if (res.status === 409) {
			alert($t('design.storage_full'));
		} else if (res.status === 400) {
			alert($t('design.kahoot_unsupported'));
		} else if (res.status === 403) {
			alert($t('design.kahoot_private'));
		} else {
			alert($t('design.kahoot_unreachable'));
		}

		is_loading = false;
	};

	const file_submit = async (e: Event) => {
		e.preventDefault();
		is_loading = true;

		const formdata = new FormData();
		formdata.append('file', file_input?.[0]);

		let res;

		if (file_input?.[0]?.name?.includes('.xlsx')) {
			res = await fetch('/api/v1/quiz/excel-import', {
				method: 'POST',
				body: formdata
			});
		} else if (file_input?.[0]?.name?.includes('.cqa')) {
			res = await fetch('/api/v1/eximport/', {
				method: 'POST',
				body: formdata
			});
		} else {
			alert($t('design.wrong_file'));
			is_loading = false;
			return;
		}

		if (res.status === 200) {
			window.location.href = '/dashboard';
		} else {
			alert($t('design.import_failed'));
		}

		is_loading = false;
	};

	onMount(() => {
		const url_from_path = page.url.searchParams.get('url');
		url_input = url_from_path ?? '';
	});
</script>

<svelte:head>
	<title>ClassQuiz - Import</title>
</svelte:head>

<div class="page page-narrow flex flex-col gap-7">
	<h1 class="page-title">{$t('words.import')}</h1>

	<form class="card flex flex-col gap-4 sm:p-7" onsubmit={submit}>
		<h2 class="section-title">{$t('import_page.a_kahoot_quiz')}</h2>
		<div>
			<label class="label" for="kahoot_url">{$t('words.url')}</label>
			<input
				id="kahoot_url"
				bind:value={url_input}
				type="url"
				class="input"
				placeholder="https://create.kahoot.it/details/..."
			/>
			<p class="text-secondary mt-1.5">{$t('import_page.url_should_look_like_this')}</p>
		</div>
		<button type="submit" class="btn btn-primary self-start" disabled={!url_valid || is_loading}>
			{$t('words.import')}
		</button>
	</form>

	<form class="card flex flex-col gap-4 sm:p-7" onsubmit={file_submit}>
		<h2 class="section-title">{$t('import_page.classquiz_quiz')}</h2>
		<div>
			<label class="label" for="import_file">.cqa / .xlsx</label>
			<input
				id="import_file"
				type="file"
				accept=".cqa,.xlsx"
				bind:files={file_input}
				class="input file:mr-4 file:rounded-lg file:border-0 file:bg-[var(--surface-2)] file:px-3 file:py-1.5 file:font-bold file:text-[var(--link)]"
			/>
		</div>
		<button type="submit" class="btn btn-primary self-start" disabled={!file_input?.length || is_loading}>
			{$t('words.import')}
		</button>
	</form>
	{#if is_loading}<Spinner my_20={false} />{/if}
</div>
