<?php get_header(); ?>

<main class="main">

	<section class="section section--light success-section">
		<div class="container success-content">
			<div class="success-icon">
				<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" width="80"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/></svg>
			</div>
			<h1 class="success-content__title">You're Booked!</h1>
			<p class="success-content__sub">Your $700 deposit has been received and your charter date is confirmed. Captain Justin will send you a full confirmation email within the next few hours.</p>

			<div class="success-details" id="successDetails">
				<!-- Populated by JS from URL params if available -->
			</div>

			<div class="success-next">
				<h2>What Happens Next</h2>
				<div class="steps-grid steps-grid--compact">
					<div class="step">
						<span class="step__number">01</span>
						<h3>Confirmation Email</h3>
						<p>Look for an email from Captain Justin with your booking details and marina meeting point.</p>
					</div>
					<div class="step">
						<span class="step__number">02</span>
						<h3>Day-Before Reminder</h3>
						<p>We'll send a reminder the evening before with the exact location and any final details.</p>
					</div>
					<div class="step">
						<span class="step__number">03</span>
						<h3>Arrive &amp; Set Sail</h3>
						<p>Arrive 15 minutes before your charter time. Your crew will be ready to welcome you aboard.</p>
					</div>
					<div class="step">
						<span class="step__number">04</span>
						<h3>Remaining Balance</h3>
						<p>Pay the remaining balance on the day by cash, card, Zelle, or Cash App — whatever's easiest.</p>
					</div>
				</div>
			</div>

			<div class="success-payment">
				<h2>Remaining Balance Payment Options</h2>
				<p class="success-payment__note">You can pay the remaining balance on the day of the charter using any of these methods:</p>
				<div class="payment-methods">
					<div class="payment-method">
						<strong>Zelle</strong>
						<span>7863890875</span>
					</div>
					<div class="payment-method">
						<strong>Cash App</strong>
						<a href="https://cash.app/$Caymanexclusive" target="_blank" rel="noopener">$Caymanexclusive</a>
					</div>
					<div class="payment-method">
						<strong>Cash</strong>
						<span>USD accepted on board</span>
					</div>
				</div>
			</div>

			<div class="success-actions">
				<a href="<?php echo esc_url( home_url( '/' ) ); ?>" class="btn btn--outline">Back to Home</a>
				<a href="<?php echo esc_url( home_url( '/our-yacht/' ) ); ?>" class="btn btn--gold">Explore the Yacht</a>
			</div>
		</div>
	</section>

</main>

<script>
document.addEventListener('DOMContentLoaded', function(){
	const params = new URLSearchParams(window.location.search);
	const date   = params.get('date');
	const slot   = params.get('slot');

	if(date || slot){
		const el = document.getElementById('successDetails');
		let html = '<div class="success-booking-summary">';
		if(date) html += '<div class="sbr"><span>Date</span><strong>' + date + '</strong></div>';
		if(slot) html += '<div class="sbr"><span>Slot</span><strong>' + decodeURIComponent(slot) + '</strong></div>';
		html += '</div>';
		el.innerHTML = html;
	}
});
</script>

<?php get_footer(); ?>
