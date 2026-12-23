<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { createForm } from 'felte';
	import { getLocalization } from '$lib/i18n';
	import { validateSchema } from '@felte/validator-yup';
	import { navbarVisible } from '$lib/stores.svelte.ts';
	import AuthCard from '$lib/components/AuthCard.svelte';

	const { t } = getLocalization();
	import reporter from '@felte/reporter-tippy';

	navbarVisible.visible = true;
	import * as yup from 'yup';

	const registerSchema = yup.object({
		email: yup.string().email('Email must be valid!').required(),
		password1: yup
			.string()
			.required()
			.min(8, 'Password must be at least 8 characters long!')
			.max(100, 'Password must be at most 100 characters long!'),
		password2: yup
			.string()
			.required()
			.test('equal', 'Passwords do not match!', function (v) {
				const ref = yup.ref('password1');
				return v === this.resolve(ref);
			}),
		username: yup
			.string()
			.required()
			.min(3, 'Username must be at least 3 characters long')
			.max(20, 'Username must be at most 20 characters long'),
		privacy_accept: yup
			.boolean()
			.oneOf([true], 'You must accept the privacy policy to register!'),
		tos_accept: yup.boolean().oneOf([true], 'You must accept the terms of service to register!')
	});

	const { form, errors, touched, isValid, isSubmitting } = createForm<
		yup.InferType<typeof registerSchema>
	>({
		validate: validateSchema(registerSchema),
		extend: [reporter()],
		onSubmit: async (values) => {
			const res = await fetch('/api/v1/users/create', {
				method: 'post',
				body: JSON.stringify({
					email: values.email,
					password: values.password1,
					username: values.username
				}),
				headers: {
					'Content-Type': 'application/json'
				}
			});
			if (res.status === 200) {
				responseData.data = '200';
			} else if (res.status === 409) {
				responseData.data = '409';
			} else if (res.status === 400) {
				responseData.data = '400';
			} else {
				responseData.data = 'error';
			}
			responseData.open = true;
		}
	});
	let responseData = $state({
		open: false,
		data: ''
	});
</script>

<svelte:head>
	<title>ClassQuiz - Register</title>
</svelte:head>

{#snippet footer()}
	{$t('register_page.already_have_account?')}
	<a href="/account/login" class="link">{$t('words.login')}</a>
{/snippet}

<AuthCard
	title={$t('register_page.greeting')}
	subtitle={$t('register_page.create_account')}
	{footer}
>
	<form use:form class="flex flex-col gap-5">
		<div>
			<label for="email" class="label">{$t('words.email')}</label>
			<input id="email" name="email" type="email" class="input" autocomplete="email"
				aria-invalid={$touched.email && Boolean($errors.email)} />
		</div>
		<div>
			<label for="username" class="label">{$t('words.username')}</label>
			<input id="username" name="username" type="text" class="input" autocomplete="username"
				aria-invalid={$touched.username && Boolean($errors.username)} />
		</div>
		<div>
			<label for="password1" class="label">{$t('words.password')}</label>
			<input id="password1" name="password1" type="password" class="input" autocomplete="new-password"
				aria-invalid={$touched.password1 && Boolean($errors.password1)} />
		</div>
		<div>
			<label for="password2" class="label">{$t('words.repeat_password')}</label>
			<input id="password2" name="password2" type="password" class="input" autocomplete="new-password"
				aria-invalid={$touched.password2 && Boolean($errors.password2)} />
		</div>
		<div class="flex flex-col gap-2">
			<label class="flex min-h-11 items-center gap-3">
				<input type="checkbox" name="privacy_accept" class="h-5 w-5 shrink-0" />
				<span>
					{$t('design.accept_1')}
					<a href="/docs/privacy-policy" class="link" target="_blank">{$t('design.privacy')}</a>
				</span>
			</label>
			<label class="flex min-h-11 items-center gap-3">
				<input type="checkbox" name="tos_accept" class="h-5 w-5 shrink-0" />
				<span>
					{$t('design.accept_1')}
					<a href="/docs/tos" class="link" target="_blank">{$t('design.tos')}</a>
				</span>
			</label>
		</div>
		<button class="btn btn-primary btn-lg w-full" disabled={!$isValid || $isSubmitting} type="submit">
			{$t('words.register')}
		</button>
	</form>
</AuthCard>

{#if responseData.open}
	{@const ok = responseData.data === '200'}
	<div class="modal-backdrop">
		<div class="modal flex max-w-md flex-col gap-4" role="alertdialog" aria-modal="true" aria-labelledby="modal-title">
			<h2 class="section-title" class:text-danger={!ok} id="modal-title">
				{ok ? $t('design.reg_ok') : $t('design.reg_fail')}
			</h2>
			<p class="text-secondary">
				{#if ok}
					{$t('design.reg_ok_text')}
				{:else if responseData.data === '409'}
					{$t('design.reg_409')}
				{:else if responseData.data === '400'}
					{$t('design.reg_400')}
				{:else}
					{$t('error_page.unknown_error_text')}
				{/if}
			</p>
			<button
				type="button"
				onclick={() => {
					responseData.open = false;
					if (ok) window.location.assign('/');
				}}
				class="btn btn-primary self-end"
			>
				{$t('words.close')}
			</button>
		</div>
	</div>
{/if}
