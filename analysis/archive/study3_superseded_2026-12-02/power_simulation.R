suppressMessages(library(lme4)); set.seed(20261104)
# Study 3 power: 3 arms (A none, B explanation, C explanation + verification gate); 3 AI-wrong profiles.
p_unaided <- c(0.40, 0.88, 0.75)        # chance unaided decision correct on each AI-wrong profile (C-05, C-06, flipped profile)
prof_eff  <- c(0.4, -0.3, 0)            # profile log-odds shifts in keeping a correct judgement
sim <- function(n, orB, orC, sdRE=0.8, base=0.78){
  id <- rep(1:(3*n), each=3); arm <- rep(rep(c("A","B","C"), each=n), each=3); prof <- rep(1:3, 3*n)
  b <- rnorm(3*n, 0, sdRE)[id]
  opp <- rbinom(length(id), 1, p_unaided[prof]) == 1
  lp <- qlogis(base) + prof_eff[prof] + ifelse(arm=="B", log(orB), ifelse(arm=="C", log(orB)+log(orC), 0)) + b
  d <- data.frame(id, arm=factor(arm, levels=c("B","A","C")), prof=factor(prof), y=rbinom(length(id),1,plogis(lp)))[opp,]
  f <- try(glmer(y ~ arm + prof + (1|id), d, binomial, control=glmerControl(optimizer="bobyqa")), silent=TRUE)
  if (inherits(f,"try-error")) return(c(NA,NA))
  s <- coef(summary(f)); pAB <- s["armA",4]; pCB <- s["armC",4]
  ok <- s["armA",1] > 0 & s["armC",1] > 0                     # predicted directions: A > B, C > B
  holm <- p.adjust(c(pAB,pCB), "holm")
  c(H1 = (holm[1] < .05) & s["armA",1] > 0, H2 = (holm[2] < .05) & s["armC",1] > 0)
}
for (sc in list(c(0.5,2.0), c(0.6,1.67))) for (n in c(100,150,200,250)) {
  r <- replicate(300, suppressWarnings(suppressMessages(sim(n, sc[1], sc[2]))))
  cat(sprintf("OR_B=%.2f OR_C/B=%.2f  n/arm=%d  power H1 (B<A)=%.2f  H2 (C>B)=%.2f\n", sc[1], sc[2], n, mean(r[1,],na.rm=TRUE), mean(r[2,],na.rm=TRUE)))
}
