function contact_num(tag)
% CN calculation function (based on resSeq numbers)
% Usage: contact_num('Adj')

% =============================
% [1] File setup and loading
% =============================
adj_file = tag;
resid_file = 'resid_list.txt';
out_file = 'cn.txt';

% Check and load adjacency matrix
if ~isfile(adj_file)
    error('Error: Adjacency file not found: %s', adj_file);
end
adj = load(adj_file);

% Read resid_list.txt
if ~isfile(resid_file)
    error('Error: Residue list file not found: %s', resid_file);
end
fid = fopen(resid_file, 'r');
resid_list = [];
while ~feof(fid)
    line = strtrim(fgetl(fid));
    if ~isempty(line)
        resid_list(end+1,1) = str2double(line);
    end
end
fclose(fid);

% =============================
% [2] Validation
% =============================
[nrows, ncols] = size(adj);
if nrows ~= ncols
    error('Error: Adjacency matrix must be square (got %d x %d)', nrows, ncols);
end
if length(resid_list) ~= nrows
    error('Error: Length mismatch: resid_list (%d) vs matrix rows (%d)', length(resid_list), nrows);
end

% =============================
% [3] Calculate Contact Number
% =============================
cn = sum(adj, 2); 

% =============================
% [4] Save results
% =============================
fid = fopen(out_file, 'w');
for i = 1:length(cn)
    fprintf(fid, '%d\t%d\n', resid_list(i), cn(i));
end
fclose(fid);

disp(['Success: CN calculation complete -> ', out_file]);
end

