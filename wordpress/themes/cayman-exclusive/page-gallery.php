<?php get_header(); ?>

<main class="main">

	<section class="page-hero page-hero--gallery">
		<div class="page-hero__overlay"></div>
		<div class="container page-hero__content">
			<p class="hero__eyebrow reveal-fade">On the Water</p>
			<h1 class="page-hero__title reveal-up">Gallery</h1>
			<p class="page-hero__subtitle reveal-fade">A glimpse of life aboard the Leopard 46PC in the Cayman Islands.</p>
		</div>
	</section>

	<section class="section section--light gallery-section">
		<div class="container">

			<?php
			// Query gallery posts or use native WP gallery
			$gallery_images = get_theme_mod( 'cec_gallery_images', [] );

			// If custom gallery images are set in Customizer, use them
			if ( ! empty( $gallery_images ) ) :
				$image_ids = explode( ',', $gallery_images );
			?>
			<div class="gallery-grid" id="galleryGrid">
				<?php foreach ( $image_ids as $img_id ) :
					$img_id  = absint( trim( $img_id ) );
					$full    = wp_get_attachment_image_url( $img_id, 'full' );
					$thumb   = wp_get_attachment_image_url( $img_id, 'large' );
					$caption = get_post_field( 'post_excerpt', $img_id );
					if ( ! $full ) continue;
				?>
				<a class="gallery-item glightbox" href="<?php echo esc_url( $full ); ?>" data-gallery="main" data-description="<?php echo esc_attr( $caption ); ?>">
					<img src="<?php echo esc_url( $thumb ); ?>" alt="<?php echo esc_attr( get_post_field( 'post_title', $img_id ) ); ?>" loading="lazy">
					<div class="gallery-item__overlay">
						<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" width="24"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/><line x1="11" y1="8" x2="11" y2="14"/><line x1="8" y1="11" x2="14" y2="11"/></svg>
					</div>
				</a>
				<?php endforeach; ?>
			</div>

			<?php else : ?>
			<!-- Placeholder grid shown when no images uploaded yet -->
			<div class="gallery-placeholder reveal-fade">
				<p class="gallery-placeholder__text">Gallery coming soon — spectacular on-water photos are being uploaded.</p>
				<a href="<?php echo esc_url( home_url( '/book-now/' ) ); ?>" class="btn btn--gold">Book Your Charter</a>
			</div>
			<?php endif; ?>

		</div>
	</section>

	<section class="cta-band">
		<div class="cta-band__overlay"></div>
		<div class="container cta-band__content reveal-fade">
			<h2 class="cta-band__headline">Create Your Own Memories</h2>
			<p class="cta-band__sub">Every charter is a chance for a story worth telling.</p>
			<a href="<?php echo esc_url( home_url( '/book-now/' ) ); ?>" class="btn btn--gold btn--lg">Book Now</a>
		</div>
	</section>

</main>

<script>
document.addEventListener('DOMContentLoaded', function(){
	if(typeof GLightbox !== 'undefined'){
		GLightbox({ selector: '.glightbox', touchNavigation: true, loop: true });
	}
});
</script>

<?php get_footer(); ?>
