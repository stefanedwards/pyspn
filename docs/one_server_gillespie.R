gillespie <- function(N, n, ...) {
  tt = 0
  x = N$M
  S = t(N$Post - N$Pre)
  u = nrow(S)
  v = ncol(S)
  tvec = vector("numeric", n)
  reac = vector("numeric", n)
  xmat = matrix(0, ncol=u, nrow=n+1)
  xmat[1,] = x
  for (i in 1:n) {
    h = N$h(x, time=tt, ...)
    if (sum(h) == 0) {
      tvec[i] = tt
      break
    }
    tt = tt + rexp(1, sum(h))
    any_infs = which(Inf == h)
    if (length(any_infs) > 1) {
      j = sample(any_infs, 1)
    } else if (length(any_infs) == 1) {
      j = any_infs
    } else {
      j = sample(v, 1, prob=h)
    }
    x = x + S[,j]
    tvec[i] = tt
    reac[i] = j
    xmat[i+1,] = x
    }
    tvec = tvec[1:i]
    xmat = xmat[1:i,]
  return(list(t=tvec, x=xmat, r=reac))
}

N <- list()
N$Places <- c("Queue", "Server")
N$Trans <- c("Arrive","Approach","Service")
N$Pre <- matrix(c(
  0, 0,
  1, 0,
  0, 1), ncol = length(N$Places), byrow = TRUE)
N$Post <- matrix(c(
  1, 0,
  0, 1,
  0, 0), ncol = length(N$Places), byrow = TRUE)

N$M <- c(0,0)
N$h <- function(y, time = 0, ...) {
  c(1,
    if (y[1] > 0) Inf else 0,
    if (y[2] > 0) 1.0/1.1 else 0
    )
}

x <-gillespie(N, 500)
wait <- diff(c(0,x$t))

mean(wait[x$r == 1], na.rm = TRUE)
mean(wait[x$r == 3], na.rm = TRUE)
