<?php
/**
 * Cayman Exclusive Charters — Theme Functions
 */

defined( 'ABSPATH' ) || exit;

define( 'CEC_THEME_VERSION', '1.0.0' );
define( 'CEC_THEME_URI', get_template_directory_uri() );
define( 'CEC_THEME_DIR', get_template_directory() );

// ---------------------------------------------------------------------------
// Theme setup
// ---------------------------------------------------------------------------

add_action( 'after_setup_theme', 'cec_theme_setup' );
function cec_theme_setup(): void {
	add_theme_support( 'title-tag' );
	add_theme_support( 'post-thumbnails' );
	add_theme_support( 'html5', [ 'search-form', 'comment-form', 'gallery', 'caption', 'style', 'script' ] );
	add_theme_support( 'custom-logo', [
		'height'      => 80,
		'width'       => 240,
		'flex-height' => true,
		'flex-width'  => true,
	] );

	register_nav_menus( [
		'primary' => __( 'Primary Navigation', 'cayman-exclusive' ),
		'footer'  => __( 'Footer Navigation', 'cayman-exclusive' ),
	] );
}

// ---------------------------------------------------------------------------
// Enqueue assets
// ---------------------------------------------------------------------------

add_action( 'wp_enqueue_scripts', 'cec_enqueue_assets' );
function cec_enqueue_assets(): void {
	// Google Fonts
	wp_enqueue_style(
		'cec-fonts',
		'https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,300;0,400;0,500;0,600;1,300;1,400&family=Inter:wght@300;400;500;600&display=swap',
		[],
		null
	);

	// Main stylesheet
	wp_enqueue_style(
		'cec-main',
		CEC_THEME_URI . '/assets/css/main.css',
		[ 'cec-fonts' ],
		CEC_THEME_VERSION
	);

	// GSAP + ScrollTrigger (from CDN)
	wp_enqueue_script(
		'gsap',
		'https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js',
		[],
		'3.12.5',
		true
	);
	wp_enqueue_script(
		'gsap-scrolltrigger',
		'https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/ScrollTrigger.min.js',
		[ 'gsap' ],
		'3.12.5',
		true
	);

	// Glightbox (gallery lightbox)
	wp_enqueue_style( 'glightbox', 'https://cdn.jsdelivr.net/npm/glightbox/dist/css/glightbox.min.css', [], '3.3.0' );
	wp_enqueue_script( 'glightbox', 'https://cdn.jsdelivr.net/npm/glightbox/dist/js/glightbox.min.js', [], '3.3.0', true );

	// Main JS
	wp_enqueue_script(
		'cec-main',
		CEC_THEME_URI . '/assets/js/main.js',
		[ 'gsap', 'gsap-scrolltrigger' ],
		CEC_THEME_VERSION,
		true
	);

	// Booking page only: FullCalendar + booking JS
	if ( is_page( 'book-now' ) ) {
		wp_enqueue_style(
			'fullcalendar',
			'https://cdn.jsdelivr.net/npm/fullcalendar@6.1.15/index.global.min.css',
			[],
			'6.1.15'
		);
		wp_enqueue_script(
			'fullcalendar',
			'https://cdn.jsdelivr.net/npm/fullcalendar@6.1.15/index.global.min.js',
			[],
			'6.1.15',
			true
		);
		wp_enqueue_script(
			'cec-booking',
			CEC_THEME_URI . '/assets/js/booking.js',
			[ 'fullcalendar' ],
			CEC_THEME_VERSION,
			true
		);
		wp_localize_script( 'cec-booking', 'cecBooking', [
			'restUrl'    => esc_url_raw( rest_url( 'charter/v1/' ) ),
			'nonce'      => wp_create_nonce( 'wp_rest' ),
			'successUrl' => home_url( '/booking-success/' ),
			'cancelUrl'  => home_url( '/book-now/' ),
		] );
	}
}

// ---------------------------------------------------------------------------
// Excerpt length
// ---------------------------------------------------------------------------

add_filter( 'excerpt_length', fn() => 20 );

// ---------------------------------------------------------------------------
// Body classes
// ---------------------------------------------------------------------------

add_filter( 'body_class', function ( array $classes ): array {
	if ( is_front_page() ) {
		$classes[] = 'is-home';
	}
	return $classes;
} );
