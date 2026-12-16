#!/bin/sh

# Psi4 environment
workdir=`pwd`
export myscratch=$workdir/scratch
export PSI_SCRATCH=$myscratch
mkdir -p $PSI_SCRATCH

export PSIDATADIR=""
export PSIDATADIR=/home/compchem/psi4conda/share/psi4

# Running Psi4 claculation
#psi4  try.inp try.out
psi4 -n 1 try.inp try.out >& try.stdout

# Removing this temporary folder after calculaion is done.
rm -r $PSI_SCRATCH
