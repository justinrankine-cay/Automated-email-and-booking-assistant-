<footer class="footer" role="contentinfo">
	<div class="footer__inner container">

		<div class="footer__col footer__brand">
			<?php if ( has_custom_logo() ) : ?>
				<?php the_custom_logo(); ?>
			<?php else : ?>
				<p class="footer__name"><?php bloginfo( 'name' ); ?></p>
			<?php endif; ?>
			<p class="footer__tagline">Private Luxury Catamaran Charters<br>Grand Cayman, Cayman Islands</p>
			<div class="footer__social">
				<a href="https://www.instagram.com/caymanexclusivecharters" target="_blank" rel="noopener" aria-label="Instagram">
					<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><rect x="2" y="2" width="20" height="20" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1" fill="currentColor" stroke="none"/></svg>
				</a>
				<a href="https://www.facebook.com/caymanexclusivecharters" target="_blank" rel="noopener" aria-label="Facebook">
					<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M18 2h-3a5 5 0 0 0-5 5v3H7v4h3v8h4v-8h3l1-4h-4V7a1 1 0 0 1 1-1h3z"/></svg>
				</a>
			</div>
		</div>

		<div class="footer__col">
			<h4 class="footer__heading">Explore</h4>
			<ul class="footer__list">
				<li><a href="<?php echo esc_url( home_url( '/' ) ); ?>">Home</a></li>
				<li><a href="<?php echo esc_url( home_url( '/our-yacht/' ) ); ?>">Our Yacht</a></li>
				<li><a href="<?php echo esc_url( home_url( '/charters-pricing/' ) ); ?>">Charters &amp; Pricing</a></li>
				<li><a href="<?php echo esc_url( home_url( '/gallery/' ) ); ?>">Gallery</a></li>
				<li><a href="<?php echo esc_url( home_url( '/book-now/' ) ); ?>">Book Now</a></li>
				<li><a href="<?php echo esc_url( home_url( '/contact/' ) ); ?>">Contact</a></li>
			</ul>
		</div>

		<div class="footer__col">
			<h4 class="footer__heading">Contact</h4>
			<ul class="footer__list footer__list--contact">
				<li>
					<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"/><polyline points="22,6 12,13 2,6"/></svg>
					<a href="mailto:captain@caymanexclusivecharters.com">captain@caymanexclusivecharters.com</a>
				</li>
				<li>
					<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07A19.5 19.5 0 0 1 4.69 13 19.79 19.79 0 0 1 1.61 4.41 2 2 0 0 1 3.6 2.21h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L7.91 9.91a16 16 0 0 0 6.18 6.18l.91-.91a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"/></svg>
					<a href="tel:+13457863890875">+1 (345) 786-3890</a>
				</li>
				<li>
					<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/></svg>
					Grand Cayman, Cayman Islands
				</li>
			</ul>
		</div>

	</div>

	<div class="footer__bottom">
		<div class="container">
			<p>&copy; <?php echo esc_html( gmdate( 'Y' ) ); ?> Cayman Exclusive Charters. All rights reserved.</p>
			<p class="footer__legal">Prices in USD &bull; Subject to weather conditions &bull; Captain reserves right to cancel for safety</p>
		</div>
	</div>
</footer>

<?php wp_footer(); ?>
</body>
</html>
