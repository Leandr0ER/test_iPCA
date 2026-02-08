import adapter from '@sveltejs/adapter-static';

/** @type {import('@sveltejs/kit').Config} */
const config = {
	kit: {
		// adapter-static is required for GitHub Pages
		adapter: adapter({
			// default output directory is 'build'
			pages: 'build',
			assets: 'build',
			fallback: '404.html',
			precompress: false,
			strict: true
		}),
		paths: {
			// Set the base path to your repository name for GitHub Pages deployment
			base: process.env.NODE_ENV === 'production' ? '/test_iPCA' : '',
		}
	}
};

export default config;
