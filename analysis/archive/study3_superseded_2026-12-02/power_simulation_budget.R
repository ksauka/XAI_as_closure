suppressMessages(library(lme4)); set.seed(4112026)
p_unaided <- c(0.40, 0.88, 0.83); prof_eff <- c(0.4,-0.3,0)
one <- function(n, arms, orB, orC, sided){
  k <- length(arms); id <- rep(1:(k*n), each=3); arm <- rep(rep(arms, each=n), each=3); prof <- rep(1:3, k*n)
  b <- rnorm(k*n,0,0.8)[id]; opp <- rbinom(length(id),1,p_unaided[prof])==1
  lp <- qlogis(.78) + prof_eff[prof] + ifelse(arm=="B",log(orB), ifelse(arm=="C",log(orB)+log(orC),0)) + b
  d <- data.frame(id, arm=factor(arm, levels=c("B",setdiff(arms,"B"))), prof=factor(prof), y=rbinom(length(id),1,plogis(lp)))[opp,]
  f <- try(glmer(y~arm+prof+(1|id), d, binomial, control=glmerControl(optimizer="bobyqa")), silent=TRUE)
  if (inherits(f,"try-error")) return(rep(NA,2)); s <- coef(summary(f))
  pv <- function(term){ z <- s[term,3]; if (sided==1) pnorm(-z) else 2*pnorm(-abs(z)) }   # predicted: A > B and C > B (positive coef vs B)
  if (k==2) return(c(pv("armA")<.05, NA))
  h <- p.adjust(c(pv("armA"), pv("armC")), "holm"); c(h[1]<.05, h[2]<.05)
}
run <- function(n, arms, orB, orC, sided){ r <- replicate(400, suppressWarnings(suppressMessages(one(n,arms,orB,orC,sided)))); round(rowMeans(r,na.rm=TRUE),2) }
for (or in c(0.5,0.6)) for (sided in c(2,1)) { a110 <- run(110, c("A","B"), or, 1, sided); cat(sprintf("OR=%.2f %s-sided | 2 arms x 110: H1 power %.2f\n", or, sided, a110[1])); next
  a2 <- run(88, c("A","B"), or, 1, sided); a3 <- run(58, c("A","B","C"), or, 1/or, sided)
  cat(sprintf("OR=%.2f %s-sided | 2 arms x 88: H1 power %.2f | 3 arms x 58: H1 %.2f, gate H2 %.2f\n", or, sided, a2[1], a3[1], a3[2]))
}
