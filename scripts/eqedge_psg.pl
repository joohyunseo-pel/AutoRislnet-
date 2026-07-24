#!/usr/bin/perl
use strict;
use warnings;

print "Running, please wait...\n";

# -----------------------------
# Verify input arguments
# -----------------------------
die "Usage: perl eqedge_psg.pl <mode> <pdbfile>\n" unless @ARGV >= 2;
my ($mode, $pdbfile) = @ARGV;

print "DEBUG: mode=$mode, pdbfile=$pdbfile\n";

die "Error: Cannot open input PDB file: $pdbfile\n"
    unless defined $pdbfile && -e $pdbfile;

my $adj_tag = $ENV{'ADJ_TAG'} // 'Adj';
my $lap_tag = $ENV{'LAP_TAG'} // 'Lap';

# -----------------------------
# Read contfile
# -----------------------------
open(my $contfh, "<", "contfile") or die("Cannot open contfile: $!\n");
my $Imin = <$contfh>;
chomp $Imin;
close($contfh);

# -----------------------------
# Read only ATOM lines
# -----------------------------
open(my $fh, "<", $pdbfile) or die("Cannot open $pdbfile: $!\n");
my @hold_pdb = grep { /^ATOM/ } <$fh>;
close($fh);

die "Error: No ATOM records found in $pdbfile\n" unless @hold_pdb;

# -----------------------------
# Debug: Verify number of carbonyl C atoms
# -----------------------------
my @f1 = grep {
    my $atom = substr($_, 12, 4);
    $atom =~ s/\s+//g;
    $atom eq 'C';
} @hold_pdb;
print "Number of atom name C records: ", scalar(@f1), "\n";

# -----------------------------
# Collect residue numbers
# Note: Exclude insertion codes
# PDB resSeq = columns 23-26 -> substr(22,4)
# -----------------------------
my %resid_hash;
foreach my $line (@hold_pdb) {
    my $resno = substr($line, 22, 4);
    $resno =~ s/\s+//g;
    next unless $resno ne '';
    $resno = int($resno);
    $resid_hash{$resno} = 1;
}

my @resid_list = sort { $a <=> $b } keys %resid_hash;
my %resid_to_index = map { $resid_list[$_] => $_ } (0 .. $#resid_list);
my $N = scalar @resid_list;

die "Error: No residues found in PDB file: $pdbfile\n" if $N == 0;

print "Residue count = $N\n";
print "First residue = $resid_list[0], Last residue = $resid_list[-1]\n";

# -----------------------------
# Normalization values
# -----------------------------
my %Norm_value = (
    ALA => 55.75, ARG => 93.78, ASN => 73.40, ASP => 75.15, CYS => 54.95,
    GLN => 78.13, GLU => 78.82, GLY => 47.31, HIS => 83.73, ILE => 67.94,
    LEU => 72.25, LYS => 69.60, MET => 69.25, PHE => 93.30, PRO => 51.33,
    SER => 61.39, THR => 63.70, TRP => 106.70, TYR => 100.71, VAL => 62.36
);

# -----------------------------
# Extract sidechain atoms
# GLY is included as an exception
# -----------------------------
my @Sidechain;
foreach my $line (@hold_pdb) {
    my $resn = substr($line, 17, 3);
    $resn =~ s/\s+//g;

    if ($resn eq 'GLY') {
        push @Sidechain, $line;
    } else {
        my $atom = substr($line, 12, 4);
        $atom =~ s/\s+//g;

        push @Sidechain, $line
            unless $atom eq 'N' || $atom eq 'CA' || $atom eq 'C' || $atom eq 'O';
    }
}

# -----------------------------
# Group sidechain atoms by residue
# -----------------------------
my %dd_side;
foreach my $line (@Sidechain) {
    my $resno = substr($line, 22, 4);
    $resno =~ s/\s+//g;
    next unless $resno ne '';
    $resno = int($resno);

    push @{ $dd_side{$resno} }, $line if exists $resid_to_index{$resno};
}

# -----------------------------
# Initialize matrices
# adj: 0
# lap: off-diagonal = -1/5000, diagonal = 0
# -----------------------------
my @adj;
my @lap;

for my $i (0 .. $N - 1) {
    for my $j (0 .. $N - 1) {
        $adj[$i][$j] = 0;
        $lap[$i][$j] = ($i == $j) ? 0 : -(1 / 5000);
    }
}

# -----------------------------
# Calculate interactions
# -----------------------------
for my $i (0 .. $N - 1) {
    for my $j ($i + 3 .. $N - 1) {
        my $resi = $resid_list[$i];
        my $resj = $resid_list[$j];

        next unless exists $dd_side{$resi} && exists $dd_side{$resj};

        my ($pairs, $total_dist) = (0, 0);

        foreach my $m (@{ $dd_side{$resi} }) {
            foreach my $n (@{ $dd_side{$resj} }) {
                my ($x1, $y1, $z1) = map { 0 + substr($m, $_, 8) } (30, 38, 46);
                my ($x2, $y2, $z2) = map { 0 + substr($n, $_, 8) } (30, 38, 46);

                my $dist = sqrt(
                    ($x2 - $x1)**2 +
                    ($y2 - $y1)**2 +
                    ($z2 - $z1)**2
                );

                if ($dist > 1.7 && $dist <= 4.5) {
                    $pairs++;
                    $total_dist += $dist;
                }
            }
        }

        if ($pairs > 0) {
            my $resn_i = substr($dd_side{$resi}[0], 17, 3);
            my $resn_j = substr($dd_side{$resj}[0], 17, 3);
            $resn_i =~ s/\s+//g;
            $resn_j =~ s/\s+//g;

            my $Norm = sqrt(($Norm_value{$resn_i} // 0) * ($Norm_value{$resn_j} // 0));

            if ($Norm > 0) {
                my $score = ($pairs / $Norm) * 100;

                if ($score > $Imin) {
                    $lap[$i][$j] = -1;
                    $adj[$i][$j] = 1;
                }
            }
        }
    }
}

# -----------------------------
# Apply symmetry and correct diagonal degrees
# -----------------------------
for my $i (0 .. $N - 1) {
    for my $j (0 .. $N - 1) {
        if ($j < $i) {
            $lap[$i][$j] = $lap[$j][$i];
            $adj[$i][$j] = $adj[$j][$i];
        }
    }

    my $deg = 0;
    $deg += $_ for @{ $lap[$i] };
    $lap[$i][$i] = -$deg;
}

# -----------------------------
# Symmetry check
# -----------------------------
my $count = 0;
for my $i (0 .. $N - 1) {
    for my $j (0 .. $N - 1) {
        $count++ if $lap[$i][$j] != $lap[$j][$i] || $adj[$i][$j] != $adj[$j][$i];
    }
}

print (($count == 0) ? "True symmetric matrix\n" : "Error: Matrix is not symmetric\n");

# -----------------------------
# Write output files
# -----------------------------
open(my $LAP, ">", $lap_tag) or die "Error: Cannot write $lap_tag\n";
open(my $ADJ, ">", $adj_tag) or die "Error: Cannot write $adj_tag\n";

for my $i (0 .. $N - 1) {
    for my $j (0 .. $N - 1) {
        printf $LAP "%8.4f", $lap[$i][$j];
        print  $ADJ "$adj[$i][$j] ";
    }
    print $LAP "\n";
    print $ADJ "\n";
}

close $LAP;
close $ADJ;

print "Done.\n";

