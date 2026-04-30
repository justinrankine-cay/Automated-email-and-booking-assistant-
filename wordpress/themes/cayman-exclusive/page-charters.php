<?php get_header(); ?>

<main class="main">

	<section class="page-hero page-hero--charters">
		<div class="page-hero__overlay"></div>
		<div class="container page-hero__content">
			<p class="hero__eyebrow reveal-fade">Choose Your Experience</p>
			<h1 class="page-hero__title reveal-up">Charters &amp; Pricing</h1>
			<p class="page-hero__subtitle reveal-fade">All-inclusive private charters from $700/hour. Every charter includes the full crew, water toys, food, and beverages.</p>
		</div>
	</section>

	<!-- Charter Option Cards -->
	<section class="section section--light" id="charter-options">
		<div class="container">
			<div class="section__header reveal-fade">
				<p class="section__eyebrow">Available Time Slots</p>
				<h2 class="section__title">Select Your Charter</h2>
			</div>

			<div class="charter-cards charter-cards--full reveal-up">

				<div class="charter-card">
					<div class="charter-card__header">
						<span class="charter-card__badge">4 Hours</span>
						<h3 class="charter-card__title">Morning Charter</h3>
						<p class="charter-card__time">9:00 AM – 1:00 PM</p>
					</div>
					<div class="charter-card__pricing">
						<div class="charter-card__price-row"><span>Base rate (4 hrs)</span><span>$2,800</span></div>
						<div class="charter-card__price-row charter-card__price-row--note"><span>Includes up to 14 guests</span></div>
						<div class="charter-card__price-row"><span>Service charge (20%)</span><span>$560</span></div>
						<div class="charter-card__price-row charter-card__price-row--total"><span>Total</span><span>$3,360</span></div>
					</div>
					<a href="<?php echo esc_url( home_url( '/book-now/' ) ); ?>" class="btn btn--gold">Book Morning</a>
				</div>

				<div class="charter-card">
					<div class="charter-card__header">
						<span class="charter-card__badge">4 Hours</span>
						<h3 class="charter-card__title">Afternoon Charter</h3>
						<p class="charter-card__time">2:00 PM – 6:00 PM</p>
					</div>
					<div class="charter-card__pricing">
						<div class="charter-card__price-row"><span>Base rate (4 hrs)</span><span>$2,800</span></div>
						<div class="charter-card__price-row charter-card__price-row--note"><span>Includes up to 14 guests</span></div>
						<div class="charter-card__price-row"><span>Service charge (20%)</span><span>$560</span></div>
						<div class="charter-card__price-row charter-card__price-row--total"><span>Total</span><span>$3,360</span></div>
					</div>
					<a href="<?php echo esc_url( home_url( '/book-now/' ) ); ?>" class="btn btn--gold">Book Afternoon</a>
				</div>

				<div class="charter-card charter-card--featured">
					<div class="charter-card__header">
						<span class="charter-card__badge">6 Hours</span>
						<h3 class="charter-card__title">Full-Day Charter</h3>
						<p class="charter-card__time">10:00 AM – 4:00 PM</p>
					</div>
					<div class="charter-card__pricing">
						<div class="charter-card__price-row"><span>Base rate (6 hrs)</span><span>$4,200</span></div>
						<div class="charter-card__price-row charter-card__price-row--note"><span>Includes up to 14 guests</span></div>
						<div class="charter-card__price-row"><span>Service charge (20%)</span><span>$840</span></div>
						<div class="charter-card__price-row charter-card__price-row--total"><span>Total</span><span>$5,040</span></div>
					</div>
					<a href="<?php echo esc_url( home_url( '/book-now/' ) ); ?>" class="btn btn--gold">Book Full Day</a>
				</div>

				<div class="charter-card">
					<div class="charter-card__header">
						<span class="charter-card__badge">6 Hours</span>
						<h3 class="charter-card__title">Full-Day Charter</h3>
						<p class="charter-card__time">11:00 AM – 5:00 PM</p>
					</div>
					<div class="charter-card__pricing">
						<div class="charter-card__price-row"><span>Base rate (6 hrs)</span><span>$4,200</span></div>
						<div class="charter-card__price-row charter-card__price-row--note"><span>Includes up to 14 guests</span></div>
						<div class="charter-card__price-row"><span>Service charge (20%)</span><span>$840</span></div>
						<div class="charter-card__price-row charter-card__price-row--total"><span>Total</span><span>$5,040</span></div>
					</div>
					<a href="<?php echo esc_url( home_url( '/book-now/' ) ); ?>" class="btn btn--gold">Book Full Day</a>
				</div>

				<div class="charter-card">
					<div class="charter-card__header">
						<span class="charter-card__badge">7 Hours</span>
						<h3 class="charter-card__title">Extended Charter</h3>
						<p class="charter-card__time">11:00 AM – 6:00 PM</p>
					</div>
					<div class="charter-card__pricing">
						<div class="charter-card__price-row"><span>Base rate (7 hrs)</span><span>$4,900</span></div>
						<div class="charter-card__price-row charter-card__price-row--note"><span>Includes up to 14 guests</span></div>
						<div class="charter-card__price-row"><span>Service charge (20%)</span><span>$980</span></div>
						<div class="charter-card__price-row charter-card__price-row--total"><span>Total</span><span>$5,880</span></div>
					</div>
					<a href="<?php echo esc_url( home_url( '/book-now/' ) ); ?>" class="btn btn--gold">Book Extended</a>
				</div>

			</div>
		</div>
	</section>

	<!-- Live Pricing Calculator -->
	<section class="section section--dark" id="calculator">
		<div class="container">
			<div class="section__header reveal-fade">
				<p class="section__eyebrow">Custom Groups</p>
				<h2 class="section__title">Pricing Calculator</h2>
				<p class="section__subtitle">Use the calculator below to get an instant quote for your group size.</p>
			</div>
			<div class="calculator reveal-up">
				<div class="calculator__controls">
					<div class="calc-field">
						<label for="calcSlot" class="calc-field__label">Charter Type</label>
						<select id="calcSlot" class="calc-field__input">
							<option value="4">Morning or Afternoon Charter (4 hrs)</option>
							<option value="6">Full-Day Charter (6 hrs)</option>
							<option value="7">Extended Charter (7 hrs)</option>
						</select>
					</div>
					<div class="calc-field">
						<label for="calcGuests" class="calc-field__label">Number of Guests</label>
						<div class="calc-field__stepper">
							<button type="button" class="stepper-btn" id="guestMinus" aria-label="Remove guest">−</button>
							<input type="number" id="calcGuests" class="calc-field__input calc-field__input--count" value="14" min="1" max="25" readonly>
							<button type="button" class="stepper-btn" id="guestPlus" aria-label="Add guest">+</button>
						</div>
					</div>
				</div>
				<div class="calculator__result">
					<div class="calc-row"><span>Base rate</span><span id="calcBase">$2,800</span></div>
					<div class="calc-row" id="calcExtraRow" style="display:none"><span>Extra guests</span><span id="calcExtra">$0</span></div>
					<div class="calc-row"><span>Subtotal</span><span id="calcSubtotal">$2,800</span></div>
					<div class="calc-row"><span>Service charge (20%)</span><span id="calcService">$560</span></div>
					<div class="calc-row calc-row--total"><span>Total</span><span id="calcTotal">$3,360</span></div>
					<div class="calc-row calc-row--deposit"><span>Deposit to confirm</span><span>$700</span></div>
				</div>
				<a href="<?php echo esc_url( home_url( '/book-now/' ) ); ?>" class="btn btn--gold btn--wide">Check Availability &amp; Book</a>
			</div>
		</div>
	</section>

	<!-- Pricing Notes & FAQ -->
	<section class="section section--light" id="faq">
		<div class="container">
			<div class="section__header reveal-fade">
				<p class="section__eyebrow">Good to Know</p>
				<h2 class="section__title">Pricing FAQ</h2>
			</div>
			<div class="faq-list reveal-up">
				<details class="faq-item">
					<summary class="faq-item__q">What's included in the price?</summary>
					<div class="faq-item__a">
						<p>All charters include: professional captain and 2 crew, jet ski, underwater scooters, water/ice/soft drinks/local beers, fresh fruit platter, light snacks, welcome drinks upon boarding, personalized welcome sign, and towels for all guests.</p>
					</div>
				</details>
				<details class="faq-item">
					<summary class="faq-item__q">How does the deposit work?</summary>
					<div class="faq-item__a">
						<p>A $700 refundable-if-weather-cancels deposit is required to confirm your booking. The remaining balance is due on the day of the charter. You can pay your deposit securely online via Stripe, or via Zelle / Cash App.</p>
					</div>
				</details>
				<details class="faq-item">
					<summary class="faq-item__q">What's the cancellation policy?</summary>
					<div class="faq-item__a">
						<p>If we cancel due to weather or safety conditions, your deposit is fully refunded. Guest cancellations made more than 7 days in advance are also fully refunded. Within 7 days, the deposit is non-refundable.</p>
					</div>
				</details>
				<details class="faq-item">
					<summary class="faq-item__q">Can I add extra guests beyond 14?</summary>
					<div class="faq-item__a">
						<p>Yes — up to 25 guests total. Additional guests beyond 14 are charged at $75 per person, subject to availability.</p>
					</div>
				</details>
				<details class="faq-item">
					<summary class="faq-item__q">Are special occasions catered for?</summary>
					<div class="faq-item__a">
						<p>Absolutely. We offer optional décor packages for birthdays, anniversaries, proposals, and corporate events. We also provide a personalized welcome sign for every booking. Contact us to discuss your vision.</p>
					</div>
				</details>
				<details class="faq-item">
					<summary class="faq-item__q">What payment methods do you accept?</summary>
					<div class="faq-item__a">
						<p>Online card payments via Stripe, Zelle (7863890875), Cash App ($Caymanexclusive), and bank wire transfers (details on request).</p>
					</div>
				</details>
			</div>
		</div>
	</section>

</main>

<script>
(function(){
	const RATE_PER_HOUR  = 700;
	const BASE_LIMIT     = 14;
	const EXTRA_FEE      = 75;
	const SERVICE_RATE   = 0.20;

	const slotEl    = document.getElementById('calcSlot');
	const guestEl   = document.getElementById('calcGuests');
	const minusBtn  = document.getElementById('guestMinus');
	const plusBtn   = document.getElementById('guestPlus');

	function fmt(n){ return '$' + n.toLocaleString('en-US'); }

	function update(){
		const hours   = parseFloat(slotEl.value);
		const guests  = parseInt(guestEl.value, 10);
		const base    = RATE_PER_HOUR * hours;
		const extra   = Math.max(0, guests - BASE_LIMIT) * EXTRA_FEE;
		const sub     = base + extra;
		const svc     = sub * SERVICE_RATE;
		const total   = sub + svc;

		document.getElementById('calcBase').textContent     = fmt(base);
		document.getElementById('calcSubtotal').textContent = fmt(sub);
		document.getElementById('calcService').textContent  = fmt(svc);
		document.getElementById('calcTotal').textContent    = fmt(total);

		const extraRow = document.getElementById('calcExtraRow');
		if(extra > 0){
			document.getElementById('calcExtra').textContent = fmt(extra);
			extraRow.style.display = '';
		} else {
			extraRow.style.display = 'none';
		}
	}

	slotEl.addEventListener('change', update);

	minusBtn.addEventListener('click', function(){
		const v = parseInt(guestEl.value, 10);
		if(v > 1){ guestEl.value = v - 1; update(); }
	});
	plusBtn.addEventListener('click', function(){
		const v = parseInt(guestEl.value, 10);
		if(v < 25){ guestEl.value = v + 1; update(); }
	});
})();
</script>

<?php get_footer(); ?>
