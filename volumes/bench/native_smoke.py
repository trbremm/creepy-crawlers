"""Emit a stand-alone C++20 scalar conformance and smoke benchmark."""

import argparse
from fractions import Fraction
import json
from pathlib import Path

EXPRESSIONS = {
    "copy": "{0}", "add": "({0}+{1})", "mul": "({0}*{1})", "half": "(-{0})",
    "clip": "std::max(-{1}, std::min({1}, {0}))",
    "threshold": "({0}>={1} ? {2} : {0}<=-{1} ? -{2} : 0.0)",
    "select": "({0} ? {1} : {2})", "nonzero": "({0}!=0.0)", "latch": "(!{2} && ({1} || {0}))",
}


def number(x):
    return repr(float(int(x) if type(x) is bool else Fraction(x)))


def stage(index, record):
    prog = record["program"]
    depth = prog["depth"]
    ins = list(prog["inputs"].values())
    outs = list(prog["outputs"].values())
    ticks = len(record["timeline"])

    def literal(xs):
        return "{" + ",".join(number(x) for x in xs) + "}"

    def rows(xs):
        return "{{" + ",".join(literal(x) for x in xs) + "}}"

    def read(arg):
        slot, delay, initial = arg
        if slot < 0:
            return number(initial)
        if delay == 0:
            return f"s[{slot}]"
        return f"(t<{delay} ? {number(initial)} : state[(t+{depth-delay})%{depth}][{slot}])"

    assignments = [f"s[{slot}]={EXPRESSIONS[op].format(*map(read,args))};"
                   for slot, op, args in prog["steps"]]
    inputs = rows([[x[1] for x in row] for row in record["timeline"]])
    expected = rows(record["trace"])
    return f"""
using In{index}=std::array<std::array<double,{len(ins)}>,{ticks}>;
using Out{index}=std::array<std::array<double,{len(outs)}>,{ticks}>;
[[gnu::noipa]] void run{index}(const In{index}& input, Out{index}& output) {{
  double state[{depth}][{len(prog["names"])}]{{}};
  for (std::size_t t=0;t<input.size();++t) {{
    auto& s=state[t%{depth}];
    {''.join(f's[{slot}]=input[t][{j}];' for j,(slot,_) in enumerate(ins))}
    {chr(10).join(assignments)}
    output[t]={{{','.join(f's[{slot}]' for slot,_ in outs)}}};
  }}
}}
const In{index} input{index}={inputs};
const Out{index} reference{index}={expected};
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("compiled", type=Path, nargs="+")
    args = parser.parse_args()
    records = [row for path in args.compiled for row in json.loads(path.read_text())["runs"]]
    if not records or records[0]["name"] != "short_return":
        parser.error("Pass the compiled reflex example first for the benchmark workload")
    code = """
    #include <algorithm>
    #include <array>
    #include <chrono>
    #include <cmath>
    #include <iomanip>
    #include <iostream>
    """
    code += "\n".join(stage(i,r) for i,r in enumerate(records))
    code += "int main() { double error=0;\n"
    for i,r in enumerate(records):
        code += f"""Out{i} output{i}{{}};
    run{i}(input{i},output{i});
    for(std::size_t t=0;t<output{i}.size();++t)
     for(std::size_t j=0;j<output{i}[t].size();++j){{
      double expected=reference{i}[t][j];
      double delta=std::abs(output{i}[t][j]-expected);
      if(!std::isfinite(delta) || delta>1e-10*std::max(1.0,std::abs(expected))) return 1;
      error=std::max(error,delta);
     }}
    """
    code += r"""
    std::cout << "max absolute error " << error << "\n";
    In0 input=input0;
    Out0 output;
    double checksum=0.0;
    auto workload=[&](int count) {
      for(int n=0;n<count;++n){
        input[0][0]=4.0+(n%7)*0.125;
        run0(input,output);
        checksum+=output[(n+6)%120][0];
      }
    };
    workload(2000);
    std::array<double,5> times;
    for(auto& sample:times){
      const auto start=std::chrono::steady_clock::now();
      workload(20000);
      sample=std::chrono::duration<double,std::micro>(std::chrono::steady_clock::now()-start).count()/20000;
    }
    std::sort(times.begin(),times.end());
    std::cout<<std::setprecision(17)<<"C++ microseconds per 120 ticks "<<times[2]<<" checksum "<<checksum<<"\n";
    }
    """
    with args.out.open("x", encoding="utf-8") as file:
        file.write(code)


if __name__ == "__main__":
    main()
